import base64
import hashlib
import json
import uuid
import requests
from django.conf import settings


def generate_x_verify(payload_b64, endpoint):
    string_to_hash = payload_b64 + endpoint + settings.PHONEPE_SALT_KEY
    sha256_hash = hashlib.sha256(string_to_hash.encode()).hexdigest()
    return f"{sha256_hash}###{settings.PHONEPE_SALT_INDEX}"


def initiate_phonepe_payment(enquiry):
    merchant_txn_id = f"TXN{uuid.uuid4().hex[:16].upper()}"
    enquiry.phonepe_txn_id = merchant_txn_id
    enquiry.save(update_fields=['phonepe_txn_id'])

    amount_paise = int(float(enquiry.total_price) * 100)

    payload = {
        "merchantId": settings.PHONEPE_MERCHANT_ID,
        "merchantTransactionId": merchant_txn_id,
        "merchantUserId": f"USER{enquiry.id}",
        "amount": amount_paise,
        "redirectUrl": f"{settings.SITE_BASE_URL}/tours/pay/return/{enquiry.id}/",
        "redirectMode": "REDIRECT",
        "callbackUrl": f"{settings.SITE_BASE_URL}/tours/pay/callback/",
        "paymentInstrument": {"type": "PAY_PAGE"},
    }

    payload_json = json.dumps(payload)
    payload_b64 = base64.b64encode(payload_json.encode()).decode()
    x_verify = generate_x_verify(payload_b64, "/pg/v1/pay")

    response = requests.post(
        f"{settings.PHONEPE_BASE_URL}/pg/v1/pay",
        json={"request": payload_b64},
        headers={
            "Content-Type": "application/json",
            "X-VERIFY": x_verify,
        },
    )
    data = response.json()
    if data.get("success"):
        return data["data"]["instrumentResponse"]["redirectInfo"]["url"]
    return None


def check_payment_status(merchant_txn_id):
    endpoint = f"/pg/v1/status/{settings.PHONEPE_MERCHANT_ID}/{merchant_txn_id}"
    string_to_hash = endpoint + settings.PHONEPE_SALT_KEY
    sha256_hash = hashlib.sha256(string_to_hash.encode()).hexdigest()
    x_verify = f"{sha256_hash}###{settings.PHONEPE_SALT_INDEX}"

    response = requests.get(
        f"{settings.PHONEPE_BASE_URL}{endpoint}",
        headers={
            "Content-Type": "application/json",
            "X-VERIFY": x_verify,
            "X-MERCHANT-ID": settings.PHONEPE_MERCHANT_ID,
        },
    )
    data = response.json()
    if data.get("success") and data.get("code") == "PAYMENT_SUCCESS":
        return "paid"
    elif data.get("code") in ("PAYMENT_ERROR", "PAYMENT_DECLINED"):
        return "failed"
    return "unpaid"