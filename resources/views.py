
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Resource


def is_admin(user):
    return user.is_superuser or (
        hasattr(user, 'userprofile') and
        user.userprofile.role == 'ADMIN'
    )


@login_required
def resource_list(request):
    resources = Resource.objects.filter(is_available=True)

    return render(request, 'resources/resource_list.html', {
        'resources': resources
    })


@login_required
@user_passes_test(is_admin)
def add_resource(request):

    if request.method == 'POST':
        Resource.objects.create(
            name=request.POST.get('name'),
            resource_type=request.POST.get('resource_type'),
            location=request.POST.get('location'),
            quantity=request.POST.get('quantity'),
            description=request.POST.get('description'),
        )

        return redirect('resource_list')

    return render(request, 'resources/add_resource.html')
