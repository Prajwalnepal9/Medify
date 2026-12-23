from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from datetime import datetime, timezone

from apps.appointments.models import Appointment
from apps.doctors.models import Doctor
from apps.patients.models import Patient

from .models import Invoice


class InvoiceViewsTests(TestCase):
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

    def test_invoice_crud_pages(self):
        self.assertEqual(self.client.get(reverse("billing:invoice_list")).status_code, 200)
        self.assertEqual(self.client.get(reverse("billing:invoice_create")).status_code, 200)
        response = self.client.post(
            reverse("billing:invoice_create"),
            {
                "patient": self.patient.pk,
                "appointment": "",
                "amount": "125.50",
                "status": "unpaid",
                "issued_on": "2030-04-01",
                "due_date": "2030-04-30",
                "notes": "Consultation",
            },
        )
        self.assertRedirects(response, reverse("billing:invoice_list"))
        invoice = Invoice.objects.get(patient=self.patient)
        self.assertEqual(
            self.client.get(
                reverse("billing:invoice_detail", args=(invoice.pk,))
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(
                reverse("billing:invoice_update", args=(invoice.pk,))
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(
                reverse("billing:invoice_delete", args=(invoice.pk,))
            ).status_code,
            200,
        )
        response = self.client.post(reverse("billing:invoice_delete", args=(invoice.pk,)))
        self.assertRedirects(response, reverse("billing:invoice_list"))
        self.assertFalse(Invoice.objects.filter(pk=invoice.pk).exists())

    def test_invoice_rejects_another_patients_appointment(self):
        other_patient = Patient.objects.create(
            full_name="Morgan Patient",
            phone="555-0102",
        )
        doctor = Doctor.objects.create(full_name="Lee Doctor", specialty="Family medicine")
        appointment = Appointment.objects.create(
            patient=other_patient,
            doctor=doctor,
            scheduled_at=datetime(2030, 4, 12, 10, 30, tzinfo=timezone.utc),
        )
        response = self.client.post(
            reverse("billing:invoice_create"),
            {
                "patient": self.patient.pk,
                "appointment": appointment.pk,
                "amount": "125.50",
                "status": "unpaid",
                "issued_on": "2030-04-01",
                "due_date": "2030-04-30",
                "notes": "",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Invoice.objects.exists())

    def test_invoice_amount_must_be_positive(self):
        response = self.client.post(
            reverse("billing:invoice_create"),
            {
                "patient": self.patient.pk,
                "appointment": "",
                "amount": "0",
                "status": "unpaid",
                "issued_on": "2030-04-01",
                "due_date": "",
                "notes": "",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Invoice.objects.exists())

    def test_invoice_due_date_cannot_precede_issue_date(self):
        response = self.client.post(
            reverse("billing:invoice_create"),
            {
                "patient": self.patient.pk,
                "appointment": "",
                "amount": "125.50",
                "status": "unpaid",
                "issued_on": "2030-04-30",
                "due_date": "2030-04-01",
                "notes": "",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "cannot be before")
        self.assertFalse(Invoice.objects.exists())
