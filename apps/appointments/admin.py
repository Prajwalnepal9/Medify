from django.contrib import admin

from .models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("scheduled_at", "patient", "doctor", "clinic", "status")
    list_filter = ("status", "scheduled_at")
    search_fields = ("patient__full_name", "doctor__full_name", "reason")
    list_select_related = ("patient", "doctor", "clinic")
    list_per_page = 25
