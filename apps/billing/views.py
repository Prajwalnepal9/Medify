from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from apps.common import CrudDeleteView, CrudSuccessMixin

from .forms import InvoiceForm
from .models import Invoice


class InvoiceListView(LoginRequiredMixin, ListView):
    model = Invoice
    template_name = "billing/invoice_list.html"
    context_object_name = "invoices"
    paginate_by = 12

    def get_queryset(self):
        queryset = super().get_queryset().select_related("patient", "appointment")
        query = self.request.GET.get("q", "").strip()
        status = self.request.GET.get("status", "").strip()
        if query:
            queryset = queryset.filter(
                Q(patient__full_name__icontains=query) | Q(notes__icontains=query)
            )
        if status in dict(Invoice.STATUS_CHOICES):
            queryset = queryset.filter(status=status)
        return queryset


class InvoiceDetailView(LoginRequiredMixin, DetailView):
    model = Invoice
    template_name = "billing/invoice_detail.html"
    context_object_name = "invoice"

    def get_queryset(self):
        return super().get_queryset().select_related("patient", "appointment")


class InvoiceCreateView(CrudSuccessMixin, LoginRequiredMixin, CreateView):
    model = Invoice
    form_class = InvoiceForm
    template_name = "billing/invoice_form.html"
    success_url = reverse_lazy("billing:invoice_list")
    create_message = "Invoice created successfully."


class InvoiceUpdateView(CrudSuccessMixin, LoginRequiredMixin, UpdateView):
    model = Invoice
    form_class = InvoiceForm
    template_name = "billing/invoice_form.html"
    success_url = reverse_lazy("billing:invoice_list")
    update_message = "Invoice updated successfully."


class InvoiceDeleteView(CrudDeleteView):
    model = Invoice
    template_name = "billing/invoice_confirm_delete.html"
    success_url = reverse_lazy("billing:invoice_list")
    delete_message = "Invoice deleted successfully."
