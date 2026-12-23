from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from apps.common import (
    ApprovedDoctorRequiredMixin,
    ClinicStaffRequiredMixin,
    CrudDeleteView,
    CrudSuccessMixin,
    PatientAccountRestrictedMixin,
)

from .forms import AppointmentForm
from .models import Appointment


class AppointmentListView(ApprovedDoctorRequiredMixin, LoginRequiredMixin, ListView):
    model = Appointment
    template_name = "appointments/appointment_list.html"
    context_object_name = "appointments"
    paginate_by = 12

    def get_queryset(self):
        queryset = super().get_queryset().select_related("patient", "doctor")
        doctor = getattr(self.request.user, "doctor_profile", None)
        patient = getattr(self.request.user, "patient_profile", None)
        if doctor:
            queryset = queryset.filter(doctor=doctor)
        elif patient:
            queryset = queryset.filter(patient=patient)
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


class AppointmentDetailView(ApprovedDoctorRequiredMixin, LoginRequiredMixin, DetailView):
    model = Appointment
    template_name = "appointments/appointment_detail.html"
    context_object_name = "appointment"

    def get_queryset(self):
        queryset = super().get_queryset().select_related("patient", "doctor", "clinic")
        doctor = getattr(self.request.user, "doctor_profile", None)
        patient = getattr(self.request.user, "patient_profile", None)
        if doctor:
            queryset = queryset.filter(doctor=doctor)
        elif patient:
            queryset = queryset.filter(patient=patient)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        related_invoices = self.object.invoices.select_related("patient")
        if getattr(self.request.user, "doctor_profile", None):
            related_invoices = related_invoices.none()
        patient = getattr(self.request.user, "patient_profile", None)
        if patient:
            related_invoices = related_invoices.filter(patient=patient)
        context["related_invoices"] = related_invoices
        return context


class AppointmentCreateView(
    ClinicStaffRequiredMixin,
    ApprovedDoctorRequiredMixin,
    CrudSuccessMixin,
    LoginRequiredMixin,
    CreateView,
):
    model = Appointment
    form_class = AppointmentForm
    template_name = "appointments/appointment_form.html"
    success_url = reverse_lazy("appointments:appointment_list")
    create_message = "Appointment created successfully."


class AppointmentUpdateView(
    ApprovedDoctorRequiredMixin,
    PatientAccountRestrictedMixin,
    CrudSuccessMixin,
    LoginRequiredMixin,
    UpdateView,
):
    model = Appointment
    form_class = AppointmentForm
    template_name = "appointments/appointment_form.html"
    success_url = reverse_lazy("appointments:appointment_list")
    update_message = "Appointment updated successfully."

    def get_queryset(self):
        queryset = super().get_queryset()
        doctor = getattr(self.request.user, "doctor_profile", None)
        if doctor:
            queryset = queryset.filter(doctor=doctor)
        return queryset

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        doctor = getattr(self.request.user, "doctor_profile", None)
        if doctor:
            kwargs["doctor_user"] = self.request.user
        return kwargs


class AppointmentDeleteView(ClinicStaffRequiredMixin, ApprovedDoctorRequiredMixin, CrudDeleteView):
    model = Appointment
    template_name = "appointments/appointment_confirm_delete.html"
    success_url = reverse_lazy("appointments:appointment_list")
    delete_message = "Appointment deleted successfully."
