from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from datetime import datetime, timezone

from apps.doctors.models import Doctor
from apps.patients.models import Patient

from .models import Appointment


class AppointmentViewsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="clinic",
            password="StrongPassphrase!459",
        )
        self.client.force_login(self.user)
        self.patient = Patient.objects.create(
            full_name="Avery Patient",
            phone="555-0101",
        )
        self.doctor = Doctor.objects.create(
            full_name="Maya Sharma",
            specialty="Cardiology",
        )

    def test_appointment_crud_pages(self):
        self.assertEqual(
            self.client.get(reverse("appointments:appointment_list")).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(reverse("appointments:appointment_create")).status_code,
            200,
        )
        response = self.client.post(
            reverse("appointments:appointment_create"),
            {
                "patient": self.patient.pk,
                "doctor": self.doctor.pk,
                "scheduled_at": "2030-04-12T10:30",
                "reason": "Annual checkup",
                "status": "scheduled",
            },
        )
        self.assertRedirects(response, reverse("appointments:appointment_list"))
        appointment = Appointment.objects.get(patient=self.patient)
        self.assertEqual(
            self.client.get(
                reverse("appointments:appointment_detail", args=(appointment.pk,))
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(
                reverse("appointments:appointment_update", args=(appointment.pk,))
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(
                reverse("appointments:appointment_delete", args=(appointment.pk,))
            ).status_code,
            200,
        )

    def test_patient_with_appointment_cannot_be_deleted(self):
        appointment = Appointment.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            scheduled_at=datetime(2030, 4, 12, 10, 30, tzinfo=timezone.utc),
        )
        response = self.client.post(
            reverse("patients:patient_delete", args=(self.patient.pk,))
        )
        self.assertRedirects(response, reverse("patients:patient_list"))
        self.assertTrue(Patient.objects.filter(pk=self.patient.pk).exists())
        self.assertTrue(Appointment.objects.filter(pk=appointment.pk).exists())
