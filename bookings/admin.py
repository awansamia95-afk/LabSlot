
from django.contrib import admin, messages
from django.db import transaction
from django.db.models import F

from .models import Booking
from resources.models import Resource
from notifications.models import Notification


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'user',
        'resource',
        'start_time',
        'end_time',
        'status',
        'return_requested',
        'returned',
    )

    list_filter = (
        'status',
        'return_requested',
        'returned',
    )

    search_fields = (
        'user__username',
        'resource__name',
    )

    ordering = ('-created_at',)

    actions = [
        'accept_bookings',
        'reject_bookings',
        'accept_return_requests',
    ]

    # ACCEPT BOOKINGS
    @admin.action(description='Accept selected bookings')
    def accept_bookings(self, request, queryset):

        count = 0

        for booking in queryset.filter(status='PENDING'):

            booking.status = 'APPROVED'
            booking.save(update_fields=['status'])

            Notification.objects.create(
                user=booking.user,
                title='Booking Approved',
                message=f'Your booking for {booking.resource.name} has been approved.',
                notification_type='APPROVAL'
            )

            count += 1

        self.message_user(
            request,
            f'{count} booking(s) accepted successfully.',
            messages.SUCCESS
        )

    # REJECT BOOKINGS
    @admin.action(description='Reject selected bookings')
    def reject_bookings(self, request, queryset):

        count = 0

        for booking in queryset.filter(status='PENDING'):

            booking.status = 'REJECTED'
            booking.save(update_fields=['status'])

            Notification.objects.create(
                user=booking.user,
                title='Booking Rejected',
                message=f'Your booking for {booking.resource.name} has been rejected.',
                notification_type='REJECTION'
            )

            count += 1

        self.message_user(
            request,
            f'{count} booking(s) rejected successfully.',
            messages.SUCCESS
        )

    # ACCEPT RESOURCE RETURN REQUESTS
    @admin.action(description='Accept selected return requests')
    def accept_return_requests(self, request, queryset):

        count = 0

        with transaction.atomic():

            for booking_id in queryset.values_list('id', flat=True):

                booking = Booking.objects.select_for_update().select_related(
                    'resource',
                    'user'
                ).get(id=booking_id)

                # Only accept valid pending return requests
                if (
                    booking.status == 'APPROVED'
                    and booking.return_requested
                    and not booking.returned
                ):

                    # Increase resource quantity
                    Resource.objects.filter(
                        id=booking.resource_id
                    ).update(
                        quantity=F('quantity') + 1
                    )

                    # Mark resource as returned
                    booking.returned = True
                    booking.save(update_fields=['returned'])

                    # Notify student
                    Notification.objects.create(
                        user=booking.user,
                        title='Resource Return Accepted',
                        message=f'Your return request for {booking.resource.name} has been accepted. Thank you for returning the resource.',
                        notification_type='RETURN'
                    )

                    count += 1

        self.message_user(
            request,
            f'{count} resource return request(s) accepted successfully.',
            messages.SUCCESS
        )
