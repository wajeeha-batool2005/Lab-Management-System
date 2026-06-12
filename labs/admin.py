from django.contrib import admin
from .models import Lab

@admin.register(Lab)
class LabAdmin(admin.ModelAdmin):
    list_display = ('name', 'location', 'owner', 'created_at')
    readonly_fields = ('owner', 'created_at', 'updated_at')

    def save_model(self, request, obj, form, change):
        if not obj.pk:
            # Lab create karte waqt owner ko auto set kar do
            obj.owner = request.user
        super().save_model(request, obj, form, change)
