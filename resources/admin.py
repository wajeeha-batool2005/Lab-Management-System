from django.contrib import admin
from .models import Resource

@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ('name', 'resource_type', 'quantity', 'lab')
    list_filter = ('resource_type', 'lab')
    search_fields = ('name',)
