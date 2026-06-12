from django.db import models
from labs.models import Lab

class Resource(models.Model):
    RESOURCE_TYPE_CHOICES = (
        ('hardware', 'Hardware'),
    )

    name = models.CharField(max_length=100)
    resource_type = models.CharField(max_length=20, choices=RESOURCE_TYPE_CHOICES, default='hardware')
    quantity = models.PositiveIntegerField(default=1)
    lab = models.ForeignKey(Lab, on_delete=models.CASCADE, related_name='resources')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.lab.name})"
