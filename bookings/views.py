
from datetime import datetime, time

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.db import transaction

from .models import Booking
from resources.models import Resource, Maintenance
from notifications.models import Notification


@login_required
def create_booking(request, resource_id):

    resource = get_object_or_404(
        Resource,
        id=resource_id,
        is_available=True,
        quantity__gt=0
    )

    if request.method == 'POST':

        start_time = request.POST.get('start_time')
        end_time = request.POST.get('end_time')

        if not start_time or not end_time:
            messages.error(request, 'Please select both times.')
            return redirect('create_booking', resource_id=resource.id)

        try:
            start = datetime.fromisoformat(start_time)
            end = datetime.fromisoformat(end_time)

            if timezone.is_naive(start):
                start = timezone.make_aware(start)

            if timezone.is_naive(end):
                end = timezone.make_aware(end)

        except (ValueError, TypeError):
            messages.error(request, 'Invalid date or time format.')
            return redirect('create_booking', resource_id=resource.id)

        now = timezone.now()

        if start <= now:
            messages.error(
                request,
                'Start time must be in the future.'
            )
            return redirect('create_booking', resource_id=resource.id)

        if end <= start:
            messages.error(
                request,
                'End time must be after start time.'
            )
            return redirect('create_booking', resource_id=resource.id)

        # Convert booking times into Pakistan local time
        start_local = timezone.localtime(start)
        end_local = timezone.localtime(end)

        # Booking must be on the same day
        if start_local.date() != end_local.date():
            messages.error(
                request,
                'Bookings must start and end on the same day.'
            )
            return redirect('create_booking', resource_id=resource.id)

        # Allowed booking hours: 8 AM to 5 PM
        opening_time = time(8, 0)
        closing_time = time(17, 0)

        if (
            start_local.time() < opening_time
            or end_local.time() > closing_time
        ):
            messages.error(
                request,
                'Resources are available only between 8:00 AM and 5:00 PM.'
            )
            return redirect('create_booking', resource_id=resource.id)

        # Check existing booking conflicts
        conflict = Booking.objects.filter(
            resource=resource,
            status__in=['PENDING', 'APPROVED'],
            start_time__lt=end,
            end_time__gt=start
        ).exists()

        # Check maintenance conflicts
        maintenance_conflict = Maintenance.objects.filter(
            resource=resource,
            is_active=True,
            start_time__lt=end,
            end_time__gt=start
        ).exists()

        if conflict or maintenance_conflict:
            messages.error(
                request,
                'This resource is not available for the selected time.'
            )
            return redirect('create_booking', resource_id=resource.id)

        # Create booking
        booking = Booking.objects.create(
            user=request.user,
            resource=resource,
            start_time=start,
            end_time=end
        )

        # Send notification
        Notification.objects.create(
            user=request.user,
            title='Booking Submitted',
            message=f'Your booking request for {resource.name} has been submitted.',
            notification_type='BOOKING'
        )

        messages.success(
            request,
            'Booking request submitted successfully!'
        )

        return redirect('my_bookings')

    return render(request, 'bookings/create_booking.html', {
        'resource': resource
    })


@login_required
def my_bookings(request):

    bookings = Booking.objects.filter(
        user=request.user
    ).select_related('resource').order_by('-created_at')

    return render(request, 'bookings/my_bookings.html', {
        'bookings': bookings
    })


@login_required
@require_POST
def request_resource_return(request, booking_id):

    with transaction.atomic():

        booking = get_object_or_404(
            Booking.objects.select_for_update(),
            id=booking_id,
            user=request.user
        )

        if booking.status != 'APPROVED':
            messages.error(
                request,
                'Only approved bookings can be returned.'
            )

        elif booking.returned:
            messages.info(
                request,
                'This resource has already been returned.'
            )

        elif booking.return_requested:
            messages.info(
                request,
                'Your return request is already submitted.'
            )

        else:
            booking.return_requested = True
            booking.save(update_fields=['return_requested'])

            Notification.objects.create(
                user=request.user,
                title='Return Request Submitted',
                message=f'Your return request for {booking.resource.name} has been submitted.',
                notification_type='RETURN'
            )

            messages.success(
                request,
                'Your return request has been submitted to Admin.'
            )

    return redirect('my_bookings')
