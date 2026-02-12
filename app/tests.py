from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class HomeViewTests(TestCase):
    def test_home_redirects_unauthenticated_user_to_login(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response["Location"])

    def test_home_returns_200_for_authenticated_user(self):
        User.objects.create_user(username="testuser", password="testpass123")
        self.client.login(username="testuser", password="testpass123")
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)

    def test_home_contains_welcome_content(self):
        User.objects.create_user(username="testuser", password="testpass123")
        self.client.login(username="testuser", password="testpass123")
        response = self.client.get(reverse("home"))
        self.assertContains(response, "Welcome")
        self.assertContains(response, "signed in")


class LoginViewTests(TestCase):
    def test_login_page_accessible_to_unauthenticated_user(self):
        response = self.client.get(reverse("login"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sign in")

    def test_login_page_accessible_when_authenticated(self):
        User.objects.create_user(username="testuser", password="testpass123")
        self.client.login(username="testuser", password="testpass123")
        response = self.client.get(reverse("login"))
        self.assertEqual(response.status_code, 200)

    def test_login_with_valid_credentials_redirects_to_home(self):
        User.objects.create_user(username="testuser", password="testpass123")
        response = self.client.post(
            reverse("login"),
            {"username": "testuser", "password": "testpass123"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], reverse("home"))

    def test_login_with_invalid_credentials_shows_error(self):
        User.objects.create_user(username="testuser", password="testpass123")
        response = self.client.post(
            reverse("login"),
            {"username": "testuser", "password": "wrongpass"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "correct username and password")

    def test_login_preserves_next_redirect(self):
        User.objects.create_user(username="testuser", password="testpass123")
        response = self.client.post(
            reverse("login") + "?next=/admin/",
            {"username": "testuser", "password": "testpass123"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/admin/")


class LogoutViewTests(TestCase):
    def test_logout_redirects_after_logging_out(self):
        User.objects.create_user(username="testuser", password="testpass123")
        self.client.login(username="testuser", password="testpass123")
        response = self.client.post(reverse("logout"))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], reverse("home"))

    def test_logout_logs_out_user(self):
        User.objects.create_user(username="testuser", password="testpass123")
        self.client.login(username="testuser", password="testpass123")
        self.client.post(reverse("logout"))
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response["Location"])


class SeedUserCommandTests(TestCase):
    def test_seed_user_creates_user(self):
        from django.core.management import call_command
        from io import StringIO

        out = StringIO()
        call_command("seed_user", stdout=out)

        user = User.objects.get(username="devuser")
        self.assertEqual(user.email, "dev@example.com")
        self.assertTrue(user.check_password("devpass123"))
        self.assertIn("Created user", out.getvalue())

    def test_seed_user_updates_existing_user(self):
        from django.core.management import call_command
        from io import StringIO

        User.objects.create_user(
            username="devuser",
            email="old@example.com",
            password="oldpass",
        )

        out = StringIO()
        call_command("seed_user", stdout=out)

        user = User.objects.get(username="devuser")
        self.assertEqual(user.email, "dev@example.com")
        self.assertTrue(user.check_password("devpass123"))
        self.assertIn("Updated user", out.getvalue())

    def test_seed_user_accepts_custom_arguments(self):
        from django.core.management import call_command

        call_command(
            "seed_user",
            username="alice",
            email="alice@example.com",
            password="alicesecret",
        )

        user = User.objects.get(username="alice")
        self.assertEqual(user.email, "alice@example.com")
        self.assertTrue(user.check_password("alicesecret"))
