
from django.db import models


class Resource(models.Model):

    RESOURCE_TYPES = [
        ('LAB', 'Computer Lab'),
        ('COMPUTER', 'Computer'),
        ('PROJECTOR', 'Projector'),
        ('OTHER', 'Other Equipment'),
    ]

    name = models.CharField(max_length=100)

    resource_type = models.CharField(
        max_length=20,
        choices=RESOURCE_TYPES
    )

    location = models.CharField(max_length=100)

    quantity = models.PositiveIntegerField(default=1)

    is_available = models.BooleanField(default=True)

    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Maintenance(models.Model):

    resource = models.ForeignKey(
        Resource,
        on_delete=models.CASCADE,
        related_name='maintenance_records'
    )

    start_time = models.DateTimeField()

    end_time = models.DateTimeField()

    reason = models.TextField(blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.resource.name} - Maintenance"
