from functools import wraps
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden, HttpResponse
from .models import TourPackage, PackageImage, Enquiry, PackagePricing, PackageFAQ
from .forms import  TourPackageForm, EnquiryForm, PricingImportForm, PackageFAQForm
from django.http import Http404
import openpyxl
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .payment_utils import initiate_phonepe_payment, check_payment_status
from datetime import date





def staff_required(view_func):
    @wraps(view_func)
    @login_required(login_url='login_phone')
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            raise Http404
        return view_func(request, *args, **kwargs)
    return wrapper


# ---------- Public views ----------

def domestic_tours_view(request):
    packages = TourPackage.objects.all()
    return render(request, 'packages/domestic_tours.html', {'packages': packages})

def package_detail_view(request, slug):
    package = get_object_or_404(TourPackage, slug=slug)
    return render(request, 'packages/package_detail.html', {'package': package})


# ---------- Admin views ----------

@staff_required
def manage_dashboard_view(request):
    packages = TourPackage.objects.all()
    return render(request, 'packages/admin/dashboard.html', {'packages': packages})

@staff_required
def manage_package_add_view(request):
    if request.method == 'POST':
        form = TourPackageForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('manage_dashboard')
    else:
        form = TourPackageForm()
    return render(request, 'packages/admin/package_form.html', {'form': form, 'mode': 'Add'})

@staff_required
def manage_package_edit_view(request, slug):
    package = get_object_or_404(TourPackage, slug=slug)
    if request.method == 'POST':
        form = TourPackageForm(request.POST, request.FILES, instance=package)
        if form.is_valid():
            form.save()
            return redirect('manage_dashboard')
    else:
        form = TourPackageForm(instance=package)
    return render(request, 'packages/admin/package_form.html', {'form': form, 'mode': 'Edit', 'package': package})

@staff_required
def manage_package_delete_view(request, slug):
    package = get_object_or_404(TourPackage, slug=slug)
    if request.method == 'POST':
        package.delete()
        return redirect('manage_dashboard')
    return render(request, 'packages/admin/package_confirm_delete.html', {'package': package})

@staff_required
def manage_package_images_view(request, slug):
    package = get_object_or_404(TourPackage, slug=slug)
    if request.method == 'POST':
        images = request.FILES.getlist('images')
        for img in images:
            PackageImage.objects.create(package=package, image=img)
        return redirect('manage_package_images', slug=slug)
    return render(request, 'packages/admin/package_images.html', {'package': package})

@staff_required
def manage_image_delete_view(request, image_id):
    image = get_object_or_404(PackageImage, id=image_id)
    slug = image.package.slug
    if request.method == 'POST':
        image.delete()
    return redirect('manage_package_images', slug=slug)




def enquiry_create_view(request, slug):
    package = get_object_or_404(TourPackage, slug=slug)

    if request.method == 'POST':
        form = EnquiryForm(request.POST)
        if form.is_valid():
            enquiry = form.save(commit=False)

            # Server-side guard: block train/combo within 30 days regardless of what the client sent
            if enquiry.travel_date and enquiry.travel_mode in ('train', 'combo'):
                if (enquiry.travel_date - date.today()).days < 30:
                    form.add_error(
                        None,
                        "Train tickets can't be booked for travel dates within the next 30 days. "
                        "Please choose the Premium (Bus) plan, or pick a travel date further out."
                    )
                    return render(request, 'packages/enquiry_form.html', {'form': form, 'package': package})

            enquiry.package = package
            enquiry.adults = enquiry.group_size or 1
            enquiry.children = 0
            if request.user.is_authenticated:
                enquiry.user = request.user
            enquiry.save()

            if enquiry.total_price:
                return redirect('initiate_payment', enquiry_id=enquiry.id)
            return redirect('enquiry_thank_you')  # fallback if no price was set

    else:
        initial = {
            'occupancy_type': request.GET.get('occupancy', ''),
            'group_size': request.GET.get('group_size') or None,
            'travel_mode': request.GET.get('mode', ''),
            'price_per_person': request.GET.get('price_per_person') or None,
            'total_price': request.GET.get('total_price') or None,
            'travel_date': request.GET.get('travel_date') or None,
        }
        if request.user.is_authenticated:
            initial.update({
                'full_name': request.user.first_name,
                'email': request.user.email,
                'phone': request.user.phone_number,
            })
        form = EnquiryForm(initial=initial)

    return render(request, 'packages/enquiry_form.html', {'form': form, 'package': package})

def package_configure_view(request, slug):
    package = get_object_or_404(TourPackage, slug=slug)
    return render(request, 'packages/package_configure.html', {'package': package})

def enquiry_thank_you_view(request):
    return render(request, 'packages/thank_you.html')


@staff_required
def manage_enquiry_list_view(request):
    status_filter = request.GET.get('status')
    enquiries = Enquiry.objects.select_related('package').all()
    if status_filter:
        enquiries = enquiries.filter(status=status_filter)
    return render(request, 'packages/admin/enquiry_list.html', {
        'enquiries': enquiries,
        'status_filter': status_filter,
        'status_choices': Enquiry.STATUS_CHOICES,
    })

@staff_required
def manage_enquiry_detail_view(request, enquiry_id):
    enquiry = get_object_or_404(Enquiry, id=enquiry_id)
    if request.method == 'POST':
        enquiry.status = request.POST.get('status', enquiry.status)
        enquiry.internal_notes = request.POST.get('internal_notes', enquiry.internal_notes)
        enquiry.save()
        return redirect('manage_enquiry_list')
    return render(request, 'packages/admin/enquiry_detail.html', {'enquiry': enquiry})

@staff_required
def manage_enquiry_list_view(request):
    status_filter = request.GET.get('status')
    enquiries = Enquiry.objects.select_related('package').all()
    if status_filter:
        enquiries = enquiries.filter(status=status_filter)
    return render(request, 'packages/admin/enquiry_list.html', {
        'enquiries': enquiries,
        'status_filter': status_filter,
        'status_choices': Enquiry.STATUS_CHOICES,
    })

@staff_required
def manage_enquiry_detail_view(request, enquiry_id):
    enquiry = get_object_or_404(Enquiry, id=enquiry_id)
    if request.method == 'POST':
        enquiry.status = request.POST.get('status', enquiry.status)
        enquiry.internal_notes = request.POST.get('internal_notes', enquiry.internal_notes)
        enquiry.save()
        return redirect('manage_enquiry_list')
    return render(request, 'packages/admin/enquiry_detail.html', {'enquiry': enquiry})

@staff_required
def manage_enquiry_quick_status_view(request, enquiry_id, new_status):
    enquiry = get_object_or_404(Enquiry, id=enquiry_id)
    valid_statuses = dict(Enquiry.STATUS_CHOICES)
    if new_status in valid_statuses:
        enquiry.status = new_status
        enquiry.save()
    return redirect('manage_enquiry_list')


@staff_required
def manage_pricing_upload_view(request, slug):
    package = get_object_or_404(TourPackage, slug=slug)
    result = None
    if request.method == 'POST':
        form = PricingImportForm(request.POST, request.FILES)
        if form.is_valid():
            wb = openpyxl.load_workbook(request.FILES['excel_file'], data_only=True)
            mode_sheet_map = {'Full Train': 'train', 'Full Bus': 'bus', 'Combo (Bus + Train)': 'combo'}
            imported = 0
            errors = []

            for sheet_name, mode_code in mode_sheet_map.items():
                if sheet_name not in wb.sheetnames:
                    errors.append(f"Sheet '{sheet_name}' not found — skipped.")
                    continue
                ws = wb[sheet_name]

                header_row = None
                price_row = None
                for row in ws.iter_rows():
                    values = [c.value for c in row]
                    if header_row is None and any(v and 'Solo' in str(v) for v in values):
                        header_row = values
                    if values[1] and 'PRICE TO BE QUOTED' in str(values[1]).upper():
                        price_row = values
                        break

                if not header_row or not price_row:
                    errors.append(f"Couldn't find pricing table in '{sheet_name}' — skipped.")
                    continue

                start_idx = next((i for i in range(2, len(header_row)) if header_row[i]), None)
                if start_idx is None:
                    errors.append(f"Couldn't locate pax columns in '{sheet_name}' — skipped.")
                    continue

                pax_num = 1
                idx = start_idx
                while idx < len(price_row) and price_row[idx] is not None and pax_num <= 10:
                    PackagePricing.objects.update_or_create(
                        package=package, travel_mode=mode_code, pax_count=pax_num,
                        defaults={'price_per_person': price_row[idx]}
                    )
                    imported += 1
                    pax_num += 1
                    idx += 1

            result = f"Imported {imported} price points."
            if errors:
                result += " Issues: " + " | ".join(errors)
    else:
        form = PricingImportForm()

    return render(request, 'packages/admin/pricing_upload.html', {
        'form': form, 'package': package, 'result': result,
        'train_rows': package.pricing_rows.filter(travel_mode='train').order_by('pax_count'),
        'combo_rows': package.pricing_rows.filter(travel_mode='combo').order_by('pax_count'),
        'bus_rows': package.pricing_rows.filter(travel_mode='bus').order_by('pax_count'),
    })


def get_live_price_view(request, slug):
    package = get_object_or_404(TourPackage, slug=slug)
    mode = request.GET.get('mode')
    try:
        pax = int(request.GET.get('pax', 1))
    except ValueError:
        pax = 1
    pax = max(1, min(pax, 10))  # hard cap at 10

    row = PackagePricing.objects.filter(package=package, travel_mode=mode, pax_count=pax).first()
    if not row:
        return JsonResponse({'found': False})
    return JsonResponse({
        'found': True,
        'price_per_person': str(row.price_per_person),
        'total_price': str(row.price_per_person * pax),
        'pax': pax,
    })

@staff_required
def manage_package_faqs_view(request, slug):
    package = get_object_or_404(TourPackage, slug=slug)
    if request.method == 'POST':
        form = PackageFAQForm(request.POST)
        if form.is_valid():
            faq = form.save(commit=False)
            faq.package = package
            faq.save()
            return redirect('manage_package_faqs', slug=slug)
    else:
        form = PackageFAQForm()
    faqs = package.faqs.all()
    return render(request, 'packages/admin/package_faqs.html', {'form': form, 'package': package, 'faqs': faqs})

@staff_required
def manage_faq_delete_view(request, faq_id):
    faq = get_object_or_404(PackageFAQ, id=faq_id)
    slug = faq.package.slug
    if request.method == 'POST':
        faq.delete()
    return redirect('manage_package_faqs', slug=slug)

from django.conf import settings

def initiate_payment_view(request, enquiry_id):
    enquiry = get_object_or_404(Enquiry, id=enquiry_id)
    if enquiry.payment_status == 'paid':
        return redirect('payment_return', enquiry_id=enquiry.id)

    if settings.PAYMENT_TEST_MODE:
        return render(request, 'packages/mock_checkout.html', {'enquiry': enquiry})

    redirect_url = initiate_phonepe_payment(enquiry)
    if redirect_url:
        return redirect(redirect_url)
    return render(request, 'packages/payment_error.html', {'enquiry': enquiry})

def mock_payment_success_view(request, enquiry_id):
    enquiry = get_object_or_404(Enquiry, id=enquiry_id)
    enquiry.payment_status = 'paid'
    enquiry.status = 'confirmed'
    enquiry.save()
    return redirect('payment_return', enquiry_id=enquiry.id)


def mock_payment_failure_view(request, enquiry_id):
    enquiry = get_object_or_404(Enquiry, id=enquiry_id)
    enquiry.payment_status = 'failed'
    enquiry.save()
    return redirect('payment_return', enquiry_id=enquiry.id)


def payment_return_view(request, enquiry_id):
    enquiry = get_object_or_404(Enquiry, id=enquiry_id)

    if not settings.PAYMENT_TEST_MODE and enquiry.phonepe_txn_id:
        status = check_payment_status(enquiry.phonepe_txn_id)
        enquiry.payment_status = status
        if status == 'paid':
            enquiry.status = 'confirmed'
        enquiry.save()

    return render(request, 'packages/payment_return.html', {'enquiry': enquiry})


@csrf_exempt
def payment_callback_view(request):
    # Server-to-server webhook from PhonePe — won't reach localhost,
    # but required for production. payment_return_view above covers local testing.
    return HttpResponse(status=200)