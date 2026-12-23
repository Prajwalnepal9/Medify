from django.contrib import admin

from .models import Invoice


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ("id", "patient", "amount", "issued_on", "due_date", "status")
    list_filter = ("status", "issued_on")
    search_fields = ("patient__full_name", "notes")
    list_select_related = ("patient", "appointment")
    list_per_page = 25
