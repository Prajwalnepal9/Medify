from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Doctor


class DoctorViewsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="clinic",
            password="StrongPassphrase!459",
        )
        self.client.force_login(self.user)

    def test_doctor_crud_pages(self):
        self.assertEqual(self.client.get(reverse("doctors:doctor_list")).status_code, 200)
        response = self.client.post(
            reverse("doctors:doctor_create"),
            {
                "full_name": "Maya Sharma",
                "specialty": "Cardiology",
                "email": "maya@example.com",
                "phone": "555-0142",
                "license_number": "LIC-204",
                "is_active": "on",
            },
        )
        self.assertRedirects(response, reverse("doctors:doctor_list"))
        doctor = Doctor.objects.get(full_name="Maya Sharma")
        self.assertEqual(
            self.client.get(reverse("doctors:doctor_detail", args=(doctor.pk,))).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(reverse("doctors:doctor_update", args=(doctor.pk,))).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(reverse("doctors:doctor_delete", args=(doctor.pk,))).status_code,
            200,
        )
        response = self.client.post(
            reverse("doctors:doctor_delete", args=(doctor.pk,))
        )
        self.assertRedirects(response, reverse("doctors:doctor_list"))
        self.assertFalse(Doctor.objects.filter(pk=doctor.pk).exists())
