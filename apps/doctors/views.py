from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from apps.common import CrudSuccessMixin, ProtectedDeleteView
from .forms import DoctorForm
from .models import Doctor


class DoctorListView(LoginRequiredMixin, ListView):
    model = Doctor
    template_name = "doctors/doctor_list.html"
    context_object_name = "doctors"
    paginate_by = 12

    def get_queryset(self):
        queryset = super().get_queryset()
        query = self.request.GET.get("q", "").strip()
        if query:
            queryset = queryset.filter(
                Q(full_name__icontains=query) | Q(specialty__icontains=query)
            )
        return queryset


class DoctorDetailView(LoginRequiredMixin, DetailView):
    model = Doctor
    template_name = "doctors/doctor_detail.html"
    context_object_name = "doctor"


class DoctorCreateView(CrudSuccessMixin, LoginRequiredMixin, CreateView):
    model = Doctor
    form_class = DoctorForm
    template_name = "doctors/doctor_form.html"
    success_url = reverse_lazy("doctors:doctor_list")
    create_message = "Doctor created successfully."


class DoctorUpdateView(CrudSuccessMixin, LoginRequiredMixin, UpdateView):
    model = Doctor
    form_class = DoctorForm
    template_name = "doctors/doctor_form.html"
    success_url = reverse_lazy("doctors:doctor_list")
    update_message = "Doctor updated successfully."


class DoctorDeleteView(ProtectedDeleteView):
    model = Doctor
    template_name = "doctors/doctor_confirm_delete.html"
    success_url = reverse_lazy("doctors:doctor_list")
    protected_message = "This doctor has appointments and cannot be deleted."
    delete_message = "Doctor deleted successfully."
