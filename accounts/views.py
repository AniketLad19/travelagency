
# Create your views here.
# accounts/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from .forms import RegisterForm
from .models import CustomUser, OTP
from django.core.mail import send_mail

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.username = form.cleaned_data['phone_number']   # phone acts as username
            user.set_unusable_password()   # no password — OTP-only login
            user.save()
            return redirect('login_phone')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})

# accounts/views.py (continued)
from smtplib import SMTPException

def login_phone_view(request):
    if request.method == 'POST':
        phone = request.POST.get('phone_number')
        try:
            user = CustomUser.objects.get(phone_number=phone)
        except CustomUser.DoesNotExist:
            return render(request, 'accounts/login_phone.html',
                          {'error': 'No account found with this phone number.'})

        otp = OTP.generate(user)
        try:
            send_mail(
                subject='Your login OTP',
                message=f'Your OTP is {otp.code}. Valid for 5 minutes.',
                from_email='TripIndia@gmail.com',
                recipient_list=[user.email],
            )
        except SMTPException:
            return render(request, 'accounts/login_phone.html',
                          {'error': 'Could not send OTP right now. Please try again in a moment.'})

        request.session['pending_user_id'] = user.id
        return redirect('verify_otp')

    return render(request, 'accounts/login_phone.html')


def verify_otp_view(request):
    user_id = request.session.get('pending_user_id')
    if not user_id:
        return redirect('login_phone')

    if request.method == 'POST':
        entered = request.POST.get('otp')
        otp = OTP.objects.filter(user_id=user_id, code=entered).last()
        if otp and otp.is_valid():
            user = CustomUser.objects.get(id=user_id)
            login(request, user)
            del request.session['pending_user_id']
            if user.is_staff:
                return redirect('manage_dashboard')
            return redirect('home')
        return render(request, 'accounts/verify_otp.html', {'error': 'Invalid or expired OTP.'})

    return render(request, 'accounts/verify_otp.html')


def logout_view(request):
    logout(request)
    return redirect('login_phone')