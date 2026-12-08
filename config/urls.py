
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    path('', include('accounts.urls')),

    path('resources/', include('resources.urls')),

    path('bookings/', include('bookings.urls')),

    path('notifications/', include('notifications.urls')),
]
