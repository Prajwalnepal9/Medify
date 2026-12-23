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
    ProtectedDeleteView,
)
from .forms import ClinicForm, DoctorAvailabilityForm, DoctorForm
from .models import Clinic, Doctor, DoctorAvailability


class DoctorListView(ApprovedDoctorRequiredMixin, LoginRequiredMixin, ListView):
    model = Doctor
    template_name = "doctors/doctor_list.html"
    context_object_name = "doctors"
    paginate_by = 12

    def get_queryset(self):
        queryset = super().get_queryset()
        doctor = getattr(self.request.user, "doctor_profile", None)
        if doctor:
            queryset = queryset.filter(pk=doctor.pk)
        elif not self.request.user.is_staff:
            queryset = queryset.filter(is_active=True)
        query = self.request.GET.get("q", "").strip()
        if query:
            queryset = queryset.filter(
                Q(full_name__icontains=query) | Q(specialty__icontains=query)
            )
        return queryset


class DoctorDetailView(ApprovedDoctorRequiredMixin, LoginRequiredMixin, DetailView):
    model = Doctor
    template_name = "doctors/doctor_detail.html"
    context_object_name = "doctor"

    def get_queryset(self):
        queryset = super().get_queryset()
        doctor = getattr(self.request.user, "doctor_profile", None)
        if doctor:
            queryset = queryset.filter(pk=doctor.pk)
        elif not self.request.user.is_staff:
            queryset = queryset.filter(is_active=True)
        return queryset


class DoctorCreateView(
    ClinicStaffRequiredMixin,
    CrudSuccessMixin,
    LoginRequiredMixin,
    CreateView,
):
    model = Doctor
    form_class = DoctorForm
    template_name = "doctors/doctor_form.html"
    success_url = reverse_lazy("doctors:doctor_list")
    create_message = "Doctor created successfully."

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        if not self.request.user.is_staff:
            form.fields.pop("is_active")
        return form

    def form_valid(self, form):
        if not self.request.user.is_staff:
            form.instance.is_active = False
        return super().form_valid(form)


class DoctorUpdateView(
    ApprovedDoctorRequiredMixin,
    PatientAccountRestrictedMixin,
    CrudSuccessMixin,
    LoginRequiredMixin,
    UpdateView,
):
    model = Doctor
    form_class = DoctorForm
    template_name = "doctors/doctor_form.html"
    success_url = reverse_lazy("doctors:doctor_list")
    update_message = "Doctor updated successfully."

    def get_queryset(self):
        queryset = super().get_queryset()
        doctor = getattr(self.request.user, "doctor_profile", None)
        if doctor:
            queryset = queryset.filter(pk=doctor.pk)
        return queryset

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        if not self.request.user.is_staff:
            form.fields.pop("is_active")
        if getattr(self.request.user, "doctor_profile", None):
            form.fields.pop("license_number")
        return form

    def form_valid(self, form):
        response = super().form_valid(form)
        if self.object.user and self.object.user.email != self.object.email:
            self.object.user.email = self.object.email
            self.object.user.save(update_fields=["email"])
        return response


class DoctorDeleteView(ClinicStaffRequiredMixin, ProtectedDeleteView):
    model = Doctor
    template_name = "doctors/doctor_confirm_delete.html"
    success_url = reverse_lazy("doctors:doctor_list")
    protected_message = "This doctor has appointments and cannot be deleted."
    delete_message = "Doctor deleted successfully."


class DoctorOwnedQuerysetMixin:
    def get_queryset(self):
        queryset = super().get_queryset()
        doctor = getattr(self.request.user, "doctor_profile", None)
        if doctor:
            if self.model is Clinic:
                queryset = queryset.filter(owner=doctor)
            else:
                queryset = queryset.filter(doctor=doctor)
        elif not self.request.user.is_staff:
            if self.model is Clinic:
                queryset = queryset.filter(owner__is_active=True)
            else:
                queryset = queryset.filter(doctor__is_active=True)
        return queryset


class ClinicListView(
    PatientAccountRestrictedMixin,
    ApprovedDoctorRequiredMixin,
    DoctorOwnedQuerysetMixin,
    LoginRequiredMixin,
    ListView,
):
    model = Clinic
    template_name = "doctors/clinic_list.html"
    context_object_name = "clinics"
    paginate_by = 12


class ClinicCreateView(
    PatientAccountRestrictedMixin,
    ApprovedDoctorRequiredMixin,
    CrudSuccessMixin,
    LoginRequiredMixin,
    CreateView,
):
    model = Clinic
    form_class = ClinicForm
    template_name = "doctors/clinic_form.html"
    success_url = reverse_lazy("doctors:clinic_list")
    create_message = "Clinic added successfully."

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["doctor_user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        doctor = getattr(self.request.user, "doctor_profile", None)
        if doctor:
            form.instance.owner = doctor
        return super().form_valid(form)


class ClinicUpdateView(
    PatientAccountRestrictedMixin,
    ApprovedDoctorRequiredMixin,
    DoctorOwnedQuerysetMixin,
    CrudSuccessMixin,
    LoginRequiredMixin,
    UpdateView,
):
    model = Clinic
    form_class = ClinicForm
    template_name = "doctors/clinic_form.html"
    success_url = reverse_lazy("doctors:clinic_list")
    update_message = "Clinic updated successfully."

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["doctor_user"] = self.request.user
        return kwargs


class ClinicDeleteView(
    PatientAccountRestrictedMixin,
    ApprovedDoctorRequiredMixin,
    DoctorOwnedQuerysetMixin,
    CrudDeleteView,
):
    model = Clinic
    template_name = "doctors/clinic_confirm_delete.html"
    success_url = reverse_lazy("doctors:clinic_list")
    delete_message = "Clinic deleted successfully."


class AvailabilityListView(
    PatientAccountRestrictedMixin,
    ApprovedDoctorRequiredMixin,
    DoctorOwnedQuerysetMixin,
    LoginRequiredMixin,
    ListView,
):
    model = DoctorAvailability
    template_name = "doctors/availability_list.html"
    context_object_name = "availability_slots"
    paginate_by = 20

    def get_queryset(self):
        return super().get_queryset().select_related("doctor", "clinic")


class AvailabilityCreateView(
    PatientAccountRestrictedMixin,
    ApprovedDoctorRequiredMixin,
    CrudSuccessMixin,
    LoginRequiredMixin,
    CreateView,
):
    model = DoctorAvailability
    form_class = DoctorAvailabilityForm
    template_name = "doctors/availability_form.html"
    success_url = reverse_lazy("doctors:availability_list")
    create_message = "Availability added successfully."

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["doctor_user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        doctor = getattr(self.request.user, "doctor_profile", None)
        if doctor:
            form.instance.doctor = doctor
        return super().form_valid(form)


class AvailabilityUpdateView(
    PatientAccountRestrictedMixin,
    ApprovedDoctorRequiredMixin,
    DoctorOwnedQuerysetMixin,
    CrudSuccessMixin,
    LoginRequiredMixin,
    UpdateView,
):
    model = DoctorAvailability
    form_class = DoctorAvailabilityForm
    template_name = "doctors/availability_form.html"
    success_url = reverse_lazy("doctors:availability_list")
    update_message = "Availability updated successfully."

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["doctor_user"] = self.request.user
        return kwargs


class AvailabilityDeleteView(
    PatientAccountRestrictedMixin,
    ApprovedDoctorRequiredMixin,
    DoctorOwnedQuerysetMixin,
    CrudDeleteView,
):
    model = DoctorAvailability
    template_name = "doctors/availability_confirm_delete.html"
    success_url = reverse_lazy("doctors:availability_list")
    delete_message = "Availability deleted successfully."
