from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class AuthenticationTests(TestCase):
    def test_signup_creates_user_with_hashed_password(self):
        response = self.client.post(
            reverse('signup'),
            {
                'username': 'newpatient',
                'email': 'patient@example.com',
                'password1': 'StrongPassphrase!459',
                'password2': 'StrongPassphrase!459',
            },
        )

        self.assertRedirects(response, reverse('login'))
        user = User.objects.get(username='newpatient')
        self.assertEqual(user.email, 'patient@example.com')
        self.assertTrue(user.check_password('StrongPassphrase!459'))
        self.assertNotEqual(user.password, 'StrongPassphrase!459')

    def test_signup_rejects_duplicate_email_case_insensitively(self):
        User.objects.create_user(
            username='existing',
            email='patient@example.com',
            password='ExistingPassphrase!459',
        )

        response = self.client.post(
            reverse('signup'),
            {
                'username': 'anotherpatient',
                'email': 'PATIENT@example.com',
                'password1': 'StrongPassphrase!459',
                'password2': 'StrongPassphrase!459',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='anotherpatient').exists())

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

    def test_admin_login_shortcut_redirects_to_admin(self):
        response = self.client.get('/accounts/login/admin')

        self.assertRedirects(
            response,
            reverse('admin:index'),
            fetch_redirect_response=False,
        )
