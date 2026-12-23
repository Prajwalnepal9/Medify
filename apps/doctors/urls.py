from django.urls import path

from . import views

app_name = "doctors"

urlpatterns = [
    path("", views.DoctorListView.as_view(), name="doctor_list"),
    path("new/", views.DoctorCreateView.as_view(), name="doctor_create"),
    path("<int:pk>/", views.DoctorDetailView.as_view(), name="doctor_detail"),
    path("<int:pk>/edit/", views.DoctorUpdateView.as_view(), name="doctor_update"),
    path("<int:pk>/delete/", views.DoctorDeleteView.as_view(), name="doctor_delete"),
]
