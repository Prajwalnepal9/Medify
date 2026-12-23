from django.contrib import admin

from .models import Clinic, Doctor, DoctorAvailability


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = (
        "full_name",
        "specialty",
        "license_number",
        "email",
        "phone",
        "is_active",
    )
    list_editable = ("is_active",)
    list_filter = ("is_active", "specialty")
    search_fields = ("full_name", "specialty", "email", "license_number")
    list_per_page = 25


@admin.register(Clinic)
class ClinicAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "phone")
    list_filter = ("owner",)
    search_fields = ("name", "address", "owner__full_name")


@admin.register(DoctorAvailability)
class DoctorAvailabilityAdmin(admin.ModelAdmin):
    list_display = (
        "doctor",
        "clinic",
        "weekday",
        "start_time",
        "end_time",
        "available_from",
        "available_until",
    )
    list_filter = ("weekday", "clinic", "doctor")
