
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .forms import RegisterForm
from .login_forms import PhoneLoginForm


def register_view(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('admin_dashboard')
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            messages.success(request, 'Welcome to GoldBet!')

            return redirect('dashboard')
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('admin_dashboard')
        return redirect('dashboard')

    if request.method == 'POST':
        form = PhoneLoginForm(request.POST)

        if form.is_valid():
            phone = form.cleaned_data['phone']
            password = form.cleaned_data['password']

            user = authenticate(
                request,
                phone=phone,
                password=password
            )

            if user is not None:
                if user.is_suspended:
                    messages.error(request, 'Your account is suspended.')
                else:
                    login(request, user)

                    if user.is_staff:
                        return redirect('admin_dashboard')

                    return redirect('dashboard')

            else:
                messages.error(
                    request,
                    'Invalid phone number or password.'
                )
    else:
        form = PhoneLoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def home_dashboard(request):
    if request.user.is_suspended:
        logout(request)
        messages.error(request, 'Your account has been suspended.')
        return redirect('login')

    return render(request, 'accounts/dashboard.html')


@login_required
def profile_view(request):
    return render(request, 'accounts/profile.html')
