from django.db import models
from labs.models import Lab

class Staff(models.Model):
    ROLE_CHOICES = (
        ('incharge', 'Incharge'),
        ('technician', 'Technician'),
        ('assistant', 'Assistant'),
    )

    full_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15, blank=True, null=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='assistant')
    labs = models.ManyToManyField(Lab, related_name='staffs')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.full_name
