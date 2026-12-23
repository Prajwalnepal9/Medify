from django.contrib import admin

from .models import Doctor


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ("full_name", "specialty", "email", "phone", "is_active")
    list_filter = ("is_active", "specialty")
    search_fields = ("full_name", "specialty", "email", "license_number")
    list_per_page = 25
