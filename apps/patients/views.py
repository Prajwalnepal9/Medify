from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from apps.common import (
    ApprovedDoctorRequiredMixin,
    ClinicStaffRequiredMixin,
    CrudSuccessMixin,
    DoctorAccountRestrictedMixin,
    ProtectedDeleteView,
)
from .forms import PatientForm
from .models import Patient


class PatientListView(ApprovedDoctorRequiredMixin, LoginRequiredMixin, ListView):
    model = Patient
    template_name = "patients/patient_list.html"
    context_object_name = "patients"
    paginate_by = 12

    def get_queryset(self):
        queryset = super().get_queryset()
        doctor = getattr(self.request.user, "doctor_profile", None)
        patient = getattr(self.request.user, "patient_profile", None)
        if doctor:
            queryset = queryset.filter(appointments__doctor=doctor).distinct()
        elif patient:
            queryset = queryset.filter(pk=patient.pk)
        query = self.request.GET.get("q", "").strip()
        if query:
            queryset = queryset.filter(
                Q(full_name__icontains=query)
                | Q(email__icontains=query)
                | Q(phone__icontains=query)
            )
        return queryset


class PatientDetailView(ApprovedDoctorRequiredMixin, LoginRequiredMixin, DetailView):
    model = Patient
    template_name = "patients/patient_detail.html"
    context_object_name = "patient"

    def get_queryset(self):
        queryset = super().get_queryset()
        doctor = getattr(self.request.user, "doctor_profile", None)
        patient = getattr(self.request.user, "patient_profile", None)
        if doctor:
            queryset = queryset.filter(appointments__doctor=doctor).distinct()
        elif patient:
            queryset = queryset.filter(pk=patient.pk)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        doctor = getattr(self.request.user, "doctor_profile", None)
        appointments = self.object.appointments.select_related("doctor")
        if doctor:
            appointments = appointments.filter(doctor=doctor)
        context["appointments"] = appointments
        return context


class PatientCreateView(
    ClinicStaffRequiredMixin,
    ApprovedDoctorRequiredMixin,
    CrudSuccessMixin,
    LoginRequiredMixin,
    CreateView,
):
    model = Patient
    form_class = PatientForm
    template_name = "patients/patient_form.html"
    success_url = reverse_lazy("patients:patient_list")
    create_message = "Patient created successfully."


class PatientUpdateView(
    ApprovedDoctorRequiredMixin,
    DoctorAccountRestrictedMixin,
    CrudSuccessMixin,
    LoginRequiredMixin,
    UpdateView,
):
    model = Patient
    form_class = PatientForm
    template_name = "patients/patient_form.html"
    success_url = reverse_lazy("patients:patient_list")
    update_message = "Patient updated successfully."

    def get_queryset(self):
        queryset = super().get_queryset()
        patient = getattr(self.request.user, "patient_profile", None)
        if patient:
            queryset = queryset.filter(pk=patient.pk)
        return queryset

    def form_valid(self, form):
        response = super().form_valid(form)
        if self.object.user and self.object.user.email != self.object.email:
            self.object.user.email = self.object.email
            self.object.user.save(update_fields=["email"])
        return response


class PatientDeleteView(ClinicStaffRequiredMixin, ApprovedDoctorRequiredMixin, ProtectedDeleteView):
    model = Patient
    template_name = "patients/patient_confirm_delete.html"
    success_url = reverse_lazy("patients:patient_list")
    protected_message = "This patient has appointments or invoices and cannot be deleted."
    delete_message = "Patient deleted successfully."
