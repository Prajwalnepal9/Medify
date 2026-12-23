from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Patient


class PatientViewsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="clinic",
            password="StrongPassphrase!459",
        )
        self.client.force_login(self.user)

    def test_patient_crud_pages(self):
        self.assertEqual(self.client.get(reverse("patients:patient_list")).status_code, 200)
        response = self.client.post(
            reverse("patients:patient_create"),
            {
                "full_name": "Avery Patient",
                "email": "avery@example.com",
                "phone": "555-0101",
                "date_of_birth": "1990-04-12",
                "gender": "prefer_not_to_say",
                "address": "12 Clinic Lane",
            },
        )
        self.assertRedirects(response, reverse("patients:patient_list"))
        patient = Patient.objects.get(full_name="Avery Patient")

        self.assertEqual(
            self.client.get(
                reverse("patients:patient_detail", args=(patient.pk,))
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(
                reverse("patients:patient_delete", args=(patient.pk,))
            ).status_code,
            200,
        )
        response = self.client.post(
            reverse("patients:patient_update", args=(patient.pk,)),
            {
                "full_name": "Avery Updated",
                "email": "avery@example.com",
                "phone": "555-0101",
                "date_of_birth": "1990-04-12",
                "gender": "prefer_not_to_say",
                "address": "12 Clinic Lane",
            },
        )
        self.assertRedirects(response, reverse("patients:patient_list"))
        patient.refresh_from_db()
        self.assertEqual(patient.full_name, "Avery Updated")

        response = self.client.post(
            reverse("patients:patient_delete", args=(patient.pk,))
        )
        self.assertRedirects(response, reverse("patients:patient_list"))
        self.assertFalse(Patient.objects.filter(pk=patient.pk).exists())

    def test_patient_pages_require_login(self):
        self.client.logout()
        response = self.client.get(reverse("patients:patient_list"))
        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('patients:patient_list')}",
        )
