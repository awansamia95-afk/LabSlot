
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import UserProfile


def home(request):
    return render(request, 'accounts/home.html')


def register_view(request):

    if request.method == 'POST':

        form = UserCreationForm(request.POST)

        if form.is_valid():

            user = form.save()

            UserProfile.objects.create(
                user=user,
                role='STUDENT'
            )

            login(request, user)

            return redirect('student_dashboard')

    else:
        form = UserCreationForm()

    return render(request, 'accounts/register.html', {
        'form': form
    })


def login_view(request):

    if request.method == 'POST':

        form = AuthenticationForm(
            request,
            data=request.POST
        )

        selected_role = request.POST.get(
            'login_role',
            'STUDENT'
        )

        if form.is_valid():

            user = form.get_user()

            is_admin = user.is_superuser

            try:
                if user.userprofile.role == 'ADMIN':
                    is_admin = True

            except UserProfile.DoesNotExist:
                pass

            if selected_role == 'ADMIN' and not is_admin:

                messages.error(
                    request,
                    'Invalid Admin username or password.'
                )

                return redirect('login')

            if selected_role == 'STUDENT' and is_admin:

                messages.error(
                    request,
                    'Please select Login as Admin.'
                )

                return redirect('login')

            login(request, user)

            if is_admin:
                return redirect('admin_dashboard')

            return redirect('student_dashboard')

        messages.error(
            request,
            'Invalid username or password.'
        )

    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {
        'form': form
    })


def logout_view(request):

    logout(request)

    return redirect('login')


@login_required
def student_dashboard(request):

    if request.user.is_superuser:
        return redirect('admin_dashboard')

    try:
        if request.user.userprofile.role == 'ADMIN':
            return redirect('admin_dashboard')

    except UserProfile.DoesNotExist:
        pass

    return render(
        request,
        'accounts/student_dashboard.html'
    )


@login_required
def admin_dashboard(request):

    is_admin = request.user.is_superuser

    try:
        if request.user.userprofile.role == 'ADMIN':
            is_admin = True

    except UserProfile.DoesNotExist:
        pass

    if not is_admin:
        return redirect('student_dashboard')

    return render(
        request,
        'accounts/admin_dashboard.html'
    )
