
from django.contrib import admin
from .models import Resource, Maintenance


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
        'resource_type',
        'location',
        'quantity',
        'is_available',
    )

    list_filter = (
        'resource_type',
        'is_available',
    )

    search_fields = (
        'name',
        'location',
    )


@admin.register(Maintenance)
class MaintenanceAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'resource',
        'start_time',
        'end_time',
        'is_active',
    )

    list_filter = ('is_active',)

    search_fields = (
        'resource__name',
        'reason',
    )
