from django.urls import path

from . import views

app_name = "doctors"

urlpatterns = [
    path("", views.DoctorListView.as_view(), name="doctor_list"),
    path("clinics/", views.ClinicListView.as_view(), name="clinic_list"),
    path("clinics/new/", views.ClinicCreateView.as_view(), name="clinic_create"),
    path("clinics/<int:pk>/edit/", views.ClinicUpdateView.as_view(), name="clinic_update"),
    path("clinics/<int:pk>/delete/", views.ClinicDeleteView.as_view(), name="clinic_delete"),
    path("availability/", views.AvailabilityListView.as_view(), name="availability_list"),
    path("availability/new/", views.AvailabilityCreateView.as_view(), name="availability_create"),
    path("availability/<int:pk>/edit/", views.AvailabilityUpdateView.as_view(), name="availability_update"),
    path("availability/<int:pk>/delete/", views.AvailabilityDeleteView.as_view(), name="availability_delete"),
    path("new/", views.DoctorCreateView.as_view(), name="doctor_create"),
    path("<int:pk>/", views.DoctorDetailView.as_view(), name="doctor_detail"),
    path("<int:pk>/edit/", views.DoctorUpdateView.as_view(), name="doctor_update"),
    path("<int:pk>/delete/", views.DoctorDeleteView.as_view(), name="doctor_delete"),
]
