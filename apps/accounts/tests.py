from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class AuthenticationTests(TestCase):
    def test_signup_creates_user_with_hashed_password(self):
        response = self.client.post(
            reverse('patient_signup'),
            {
                'username': 'newpatient',
                'email': 'patient@example.com',
                'password1': 'StrongPassphrase!459',
                'password2': 'StrongPassphrase!459',
                'role': 'patient',
                'full_name': 'New Patient',
                'phone': '555-0190',
            },
        )

        self.assertRedirects(response, reverse('login'))
        user = User.objects.get(username='newpatient')
        self.assertEqual(user.email, 'patient@example.com')
        self.assertTrue(user.check_password('StrongPassphrase!459'))
        self.assertNotEqual(user.password, 'StrongPassphrase!459')
        self.assertTrue(user.password.startswith('bcrypt_sha256$'))
        self.assertEqual(user.patient_profile.full_name, 'New Patient')

    def test_signup_rejects_duplicate_email_case_insensitively(self):
        User.objects.create_user(
            username='existing',
            email='patient@example.com',
            password='ExistingPassphrase!459',
        )

        response = self.client.post(
            reverse('patient_signup'),
            {
                'username': 'anotherpatient',
                'email': 'PATIENT@example.com',
                'password1': 'StrongPassphrase!459',
                'password2': 'StrongPassphrase!459',
                'role': 'patient',
                'full_name': 'Another Patient',
                'phone': '555-0191',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='anotherpatient').exists())

    def test_numeric_only_password_is_rejected_for_patient_and_doctor_signup(self):
        registration_data = {
            'email': 'new@example.com',
            'password1': '12345678',
            'password2': '12345678',
            'full_name': 'New Account',
            'phone': '555-0190',
        }
        patient_data = {
            **registration_data,
            'username': 'numericpatient',
        }
        doctor_data = {
            **registration_data,
            'username': 'numericdoctor',
            'specialty': 'Family medicine',
            'license_number': 'LIC-NUMERIC-01',
            'clinic_name': 'North Clinic',
            'clinic_address': '10 Main Street',
            'weekday': '0',
            'start_time': '09:00',
            'end_time': '17:00',
            'available_from': '2030-01-01',
        }

        for route, data in (
            ('patient_signup', patient_data),
            ('doctor_signup', doctor_data),
        ):
            with self.subTest(route=route):
                response = self.client.post(reverse(route), data)
                self.assertContains(response, 'This password is entirely numeric.')
                self.assertFalse(User.objects.filter(username=data['username']).exists())

    def test_login_protects_home_and_logout_clears_session(self):
        User.objects.create_user(
            username='patient',
            password='StrongPassphrase!459',
        )

        self.assertRedirects(
            self.client.get(reverse('home')),
            f"{reverse('login')}?next={reverse('home')}",
        )
        response = self.client.post(
            reverse('login'),
            {'username': 'patient', 'password': 'StrongPassphrase!459'},
        )
        self.assertRedirects(response, reverse('home'))
        self.assertEqual(self.client.get(reverse('home')).status_code, 200)

        response = self.client.post(reverse('logout'))
        self.assertRedirects(response, reverse('login'))
        self.assertRedirects(
            self.client.get(reverse('home')),
            f"{reverse('login')}?next={reverse('home')}",
        )

    def test_authentication_templates_render(self):
        self.assertEqual(self.client.get(reverse('login')).status_code, 200)
        self.assertEqual(self.client.get(reverse('signup')).status_code, 200)
        self.assertEqual(self.client.get(reverse('patient_signup')).status_code, 200)
        self.assertEqual(self.client.get(reverse('doctor_signup')).status_code, 200)
        self.assertEqual(self.client.get(reverse('password_reset')).status_code, 200)
        self.assertEqual(self.client.get(reverse('password_reset_done')).status_code, 200)
        self.assertEqual(
            self.client.get(
                reverse('password_reset_confirm', args=('MQ', 'invalid-token'))
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(reverse('password_reset_complete')).status_code,
            200,
        )

    def test_signup_chooser_links_to_separate_registration_pages(self):
        response = self.client.get(reverse('signup'))
        self.assertContains(response, reverse('patient_signup'))
        self.assertContains(response, reverse('doctor_signup'))
        self.assertContains(response, 'Register as a patient')
        self.assertContains(response, 'Register as a doctor')

    def test_registration_pages_only_render_their_role_fields(self):
        patient_response = self.client.get(reverse('patient_signup'))
        self.assertContains(patient_response, 'Date of birth')
        self.assertNotContains(patient_response, 'Specialty')
        self.assertContains(patient_response, 'data-password-toggle', count=2)

        doctor_response = self.client.get(reverse('doctor_signup'))
        self.assertContains(doctor_response, 'Specialty')
        self.assertContains(doctor_response, 'License number')
        self.assertNotContains(doctor_response, 'Date of birth')
        self.assertContains(doctor_response, 'data-password-toggle', count=2)

    def test_login_page_has_password_visibility_toggle(self):
        response = self.client.get(reverse('login'))
        self.assertContains(response, 'data-password-toggle')
        self.assertContains(response, 'aria-controls="id_password"')
        self.assertContains(response, 'data-password-hide-icon aria-hidden="true"')
        self.assertContains(response, 'data-password-show-icon aria-hidden="true" hidden')

    def test_patient_signup_cannot_view_another_patient_records(self):
        from apps.appointments.models import Appointment
        from apps.billing.models import Invoice
        from apps.doctors.models import Doctor
        from apps.patients.models import Patient
        from datetime import datetime, timezone

        user = User.objects.create_user(
            username='portalpatient',
            email='portal@example.com',
            password='StrongPassphrase!459',
        )
        patient = Patient.objects.create(
            user=user,
            full_name='Portal Patient',
            email=user.email,
            phone='555-0120',
        )
        other_patient = Patient.objects.create(
            full_name='Private Patient',
            phone='555-0121',
        )
        doctor = Doctor.objects.create(
            full_name='Portal Doctor',
            specialty='General medicine',
        )
        own_appointment = Appointment.objects.create(
            patient=patient,
            doctor=doctor,
            scheduled_at=datetime(2030, 4, 12, 10, 30, tzinfo=timezone.utc),
        )
        other_appointment = Appointment.objects.create(
            patient=other_patient,
            doctor=doctor,
            scheduled_at=datetime(2030, 4, 12, 11, 30, tzinfo=timezone.utc),
        )
        own_invoice = Invoice.objects.create(
            patient=patient,
            amount='50.00',
        )
        other_invoice = Invoice.objects.create(
            patient=other_patient,
            amount='75.00',
        )

        self.client.force_login(user)
        self.assertContains(self.client.get(reverse('home')), 'Portal Patient')
        self.assertContains(
            self.client.get(reverse('appointments:appointment_list')),
            'Portal Patient',
        )
        self.assertNotContains(
            self.client.get(reverse('appointments:appointment_list')),
            'Private Patient',
        )
        self.assertEqual(
            self.client.get(
                reverse('appointments:appointment_detail', args=(other_appointment.pk,))
            ).status_code,
            404,
        )
        self.assertContains(
            self.client.get(reverse('billing:invoice_list')),
            f'#{own_invoice.pk}',
        )
        self.assertNotContains(
            self.client.get(reverse('billing:invoice_list')),
            f'#{other_invoice.pk}',
        )
        self.assertEqual(
            self.client.get(
                reverse('billing:invoice_detail', args=(other_invoice.pk,))
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.get(reverse('appointments:appointment_create')).status_code,
            403,
        )
        self.assertEqual(
            self.client.get(reverse('billing:invoice_create')).status_code,
            403,
        )
        self.assertEqual(
            self.client.get(
                reverse('appointments:appointment_detail', args=(own_appointment.pk,))
            ).status_code,
            200,
        )

    def test_admin_login_shortcut_redirects_to_admin(self):
        for path in (
            '/accounts/login/admin',
            '/accounts/manage',
            '/accounts/manage/',
        ):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertRedirects(
                    response,
                    reverse('admin:index'),
                    fetch_redirect_response=False,
                )
