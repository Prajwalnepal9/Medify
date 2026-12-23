from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from apps.common import CrudDeleteView, CrudSuccessMixin

from .forms import AppointmentForm
from .models import Appointment


class AppointmentListView(LoginRequiredMixin, ListView):
    model = Appointment
    template_name = "appointments/appointment_list.html"
    context_object_name = "appointments"
    paginate_by = 12

    def get_queryset(self):
        queryset = super().get_queryset().select_related("patient", "doctor")
        query = self.request.GET.get("q", "").strip()
        status = self.request.GET.get("status", "").strip()
        if query:
            queryset = queryset.filter(
                Q(patient__full_name__icontains=query)
                | Q(doctor__full_name__icontains=query)
                | Q(reason__icontains=query)
            )
        if status in dict(Appointment.STATUS_CHOICES):
            queryset = queryset.filter(status=status)
        return queryset


class AppointmentDetailView(LoginRequiredMixin, DetailView):
    model = Appointment
    template_name = "appointments/appointment_detail.html"
    context_object_name = "appointment"

    def get_queryset(self):
        return super().get_queryset().select_related("patient", "doctor")


class AppointmentCreateView(CrudSuccessMixin, LoginRequiredMixin, CreateView):
    model = Appointment
    form_class = AppointmentForm
    template_name = "appointments/appointment_form.html"
    success_url = reverse_lazy("appointments:appointment_list")
    create_message = "Appointment created successfully."


class AppointmentUpdateView(CrudSuccessMixin, LoginRequiredMixin, UpdateView):
    model = Appointment
    form_class = AppointmentForm
    template_name = "appointments/appointment_form.html"
    success_url = reverse_lazy("appointments:appointment_list")
    update_message = "Appointment updated successfully."


class AppointmentDeleteView(CrudDeleteView):
    model = Appointment
    template_name = "appointments/appointment_confirm_delete.html"
    success_url = reverse_lazy("appointments:appointment_list")
    delete_message = "Appointment deleted successfully."
