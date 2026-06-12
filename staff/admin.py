from django.contrib import admin
from .models import Staff

@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'role')
    list_filter = ('role',)
    search_fields = ('full_name', 'email')
