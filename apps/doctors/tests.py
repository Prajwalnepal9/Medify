from datetime import date, datetime, time, timezone

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from apps.appointments.models import Appointment
from apps.patients.models import Patient

from apps.appointments.forms import AppointmentForm
from .models import Clinic, Doctor, DoctorAvailability


class DoctorViewsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="clinic",
            password="StrongPassphrase!459",
            is_staff=True,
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


class DoctorRegistrationTests(TestCase):
    def registration_data(self, **overrides):
        data = {
            "role": "doctor",
            "username": "newdoctor",
            "email": "newdoctor@example.com",
            "password1": "UniqueStrongPhrase!987",
            "password2": "UniqueStrongPhrase!987",
            "full_name": "Avery Doctor",
            "specialty": "Family medicine",
            "phone": "555-0155",
            "license_number": "LIC-NEW-123",
            "clinic_name": "North Clinic",
            "clinic_address": "10 Main Street",
            "clinic_phone": "555-0110",
            "weekday": "0",
            "start_time": "09:00",
            "end_time": "17:00",
            "available_from": "2030-01-01",
            "available_until": "",
        }
        data.update(overrides)
        return data

    def test_registration_creates_pending_doctor_clinic_and_hours(self):
        response = self.client.post(
            reverse("doctor_signup"),
            self.registration_data(),
        )

        self.assertRedirects(response, reverse("login"))
        user = User.objects.get(username="newdoctor")
        doctor = user.doctor_profile
        self.assertFalse(doctor.is_active)
        self.assertEqual(doctor.license_number, "LIC-NEW-123")
        self.assertTrue(user.check_password("UniqueStrongPhrase!987"))
        self.assertTrue(user.password.startswith("bcrypt_sha256$"))
        clinic = doctor.clinics.get(name="North Clinic")
        availability = doctor.availability.get(clinic=clinic)
        self.assertEqual(availability.weekday, 0)
        self.assertEqual(availability.start_time, time(9, 0))
        self.assertEqual(availability.end_time, time(17, 0))

        self.client.force_login(user)
        self.assertContains(self.client.get(reverse("home")), "pending approval")
        self.assertEqual(
            self.client.get(reverse("patients:patient_list")).status_code,
            302,
        )

    def test_registration_rejects_duplicate_license_and_invalid_hours(self):
        Doctor.objects.create(
            full_name="Existing Doctor",
            specialty="Cardiology",
            license_number="LIC-NEW-123",
        )
        response = self.client.post(
            reverse("doctor_signup"),
            self.registration_data(start_time="18:00"),
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="newdoctor").exists())

    def test_approved_doctor_only_accesses_assigned_clinical_data(self):
        user = User.objects.create_user(
            username="doctor-login",
            password="UniqueStrongPhrase!987",
        )
        doctor = Doctor.objects.create(
            user=user,
            full_name="Avery Doctor",
            specialty="Family medicine",
            license_number="LIC-OWN-88",
            is_active=True,
        )
        other_doctor = Doctor.objects.create(
            full_name="Other Doctor",
            specialty="Cardiology",
            license_number="LIC-OTHER-99",
            is_active=True,
        )
        clinic = Clinic.objects.create(
            owner=doctor,
            name="Doctor's Clinic",
            address="10 Main Street",
        )
        other_clinic = Clinic.objects.create(
            owner=other_doctor,
            name="Other Clinic",
            address="20 Main Street",
        )
        own_patient = Patient.objects.create(full_name="Own Patient", phone="555-0101")
        other_patient = Patient.objects.create(
            full_name="Other Patient",
            phone="555-0102",
        )
        own_appointment = Appointment.objects.create(
            patient=own_patient,
            doctor=doctor,
            clinic=clinic,
            scheduled_at=datetime(2030, 1, 7, 10, 0, tzinfo=timezone.utc),
        )
        other_appointment = Appointment.objects.create(
            patient=other_patient,
            doctor=other_doctor,
            clinic=other_clinic,
            scheduled_at=datetime(2030, 1, 7, 11, 0, tzinfo=timezone.utc),
        )

        self.client.force_login(user)

        response = self.client.get(reverse("appointments:appointment_list"))
        self.assertContains(response, "Own Patient")
        self.assertNotContains(response, "Other Patient")
        self.assertEqual(
            self.client.get(
                reverse("appointments:appointment_detail", args=(other_appointment.pk,))
            ).status_code,
            404,
        )
        response = self.client.get(reverse("patients:patient_list"))
        self.assertContains(response, "Own Patient")
        self.assertNotContains(response, "Other Patient")
        self.assertEqual(
            self.client.get(
                reverse("doctors:clinic_update", args=(other_clinic.pk,))
            ).status_code,
            404,
        )
        self.assertEqual(self.client.get(reverse("billing:invoice_list")).status_code, 403)
        self.assertEqual(
            self.client.get(
                reverse("patients:patient_update", args=(own_patient.pk,))
            ).status_code,
            403,
        )
        self.assertEqual(
            self.client.get(
                reverse("appointments:appointment_update", args=(own_appointment.pk,))
            ).status_code,
            200,
        )

    def test_appointment_must_match_clinic_hours(self):
        doctor = Doctor.objects.create(
            full_name="Hours Doctor",
            specialty="General medicine",
            license_number="LIC-HOURS-100",
        )
        clinic = Clinic.objects.create(
            owner=doctor,
            name="Hours Clinic",
            address="30 Main Street",
        )
        DoctorAvailability.objects.create(
            doctor=doctor,
            clinic=clinic,
            weekday=0,
            start_time=time(9, 0),
            end_time=time(17, 0),
            available_from=date(2030, 1, 1),
        )
        patient = Patient.objects.create(full_name="Schedule Patient", phone="555-0103")
        form_data = {
            "patient": patient.pk,
            "doctor": doctor.pk,
            "clinic": clinic.pk,
            "scheduled_at": "2030-01-07T10:00",
            "reason": "Consultation",
            "status": "scheduled",
        }
        self.assertTrue(AppointmentForm(data=form_data).is_valid())

        form_data["scheduled_at"] = "2030-01-07T18:00"
        form = AppointmentForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn("scheduled_at", form.errors)

    def test_availability_periods_cannot_overlap(self):
        doctor = Doctor.objects.create(
            full_name="Overlap Doctor",
            specialty="General medicine",
            license_number="LIC-OVERLAP-100",
        )
        clinic = Clinic.objects.create(
            owner=doctor,
            name="Overlap Clinic",
            address="40 Main Street",
        )
        DoctorAvailability.objects.create(
            doctor=doctor,
            clinic=clinic,
            weekday=1,
            start_time=time(9, 0),
            end_time=time(12, 0),
            available_from=date(2030, 1, 1),
            available_until=date(2030, 6, 30),
        )
        overlapping = DoctorAvailability(
            doctor=doctor,
            clinic=clinic,
            weekday=1,
            start_time=time(11, 0),
            end_time=time(13, 0),
            available_from=date(2030, 3, 1),
            available_until=date(2030, 9, 30),
        )

        with self.assertRaises(ValidationError):
            overlapping.full_clean()
