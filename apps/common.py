from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.db.models.deletion import ProtectedError
from django.shortcuts import redirect
from django.views.generic import DeleteView


class CrudSuccessMixin:
    create_message = "Record created successfully."
    update_message = "Record updated successfully."
    delete_message = "Record deleted successfully."

    def form_valid(self, form):
        is_create = self.object is None if hasattr(self, "object") else False
        response = super().form_valid(form)
        messages.success(
            self.request,
            self.create_message if is_create else self.update_message,
        )
        return response


class CrudDeleteView(LoginRequiredMixin, DeleteView):
    delete_message = "Record deleted successfully."

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, self.delete_message)
        return response


class ProtectedDeleteView(CrudDeleteView):
    protected_message = "This record is connected to other clinic records and cannot be deleted."

    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except ProtectedError:
            messages.error(self.request, self.protected_message)
            return redirect(self.get_success_url())


class ApprovedDoctorRequiredMixin:
    def dispatch(self, request, *args, **kwargs):
        doctor = getattr(request.user, "doctor_profile", None)
        if doctor and not doctor.is_active:
            messages.info(
                request,
                "Your doctor application is waiting for license approval.",
            )
            return redirect("home")
        return super().dispatch(request, *args, **kwargs)


class ClinicStaffRequiredMixin:
    def dispatch(self, request, *args, **kwargs):
        if (
            getattr(request.user, "doctor_profile", None)
            or getattr(request.user, "patient_profile", None)
        ):
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)


class PatientAccountRestrictedMixin:
    def dispatch(self, request, *args, **kwargs):
        if getattr(request.user, "patient_profile", None):
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)


class DoctorAccountRestrictedMixin:
    def dispatch(self, request, *args, **kwargs):
        if getattr(request.user, "doctor_profile", None):
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)
