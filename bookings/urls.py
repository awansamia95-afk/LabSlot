
from django.urls import path
from . import views

urlpatterns = [
    path(
        'create/<int:resource_id>/',
        views.create_booking,
        name='create_booking'
    ),

    path(
        'my-bookings/',
        views.my_bookings,
        name='my_bookings'
    ),

    path(
        'return/<int:booking_id>/',
        views.request_resource_return,
        name='request_resource_return'
    ),
]
