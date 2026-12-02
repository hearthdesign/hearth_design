import tempfile
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import translation

from .forms import ContactForm
from .models import ContactSubmission, Print, Theme

# ======================================================
# Model Tests
# ======================================================


class ThemeModelTest(TestCase):
    def test_theme_creation(self):

        theme = Theme.objects.create(
            name="Nature",
            slug="nature",
        )

        self.assertEqual(theme.name, "Nature")
        self.assertEqual(theme.slug, "nature")


class PrintModelTest(TestCase):
    def test_print_creation(self):

        print_obj = Print.objects.create(
            title="Forest Path",
            type="photo",
            stock=5,
            price=Decimal("25.00"),
        )

        self.assertEqual(print_obj.title, "Forest Path")

        self.assertEqual(print_obj.stock, 5)

        self.assertTrue(print_obj.in_stock)


# ======================================================
# Print Create Test
# ======================================================


class PrintCrudTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(
            username="editor",
            password="testpassword123",
            is_staff=True,
        )
        self.upload_url = reverse("upload_print")
        self.tiny_gif = (
            b"GIF89a\x01\x00\x01\x00\x80\x00\x00\xff\xff\xff"
            b"\x00\x00\x00!\xf9\x04\x01\x00\x00\x00\x00,\x00\x00"
            b"\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;"
        )

    def test_anonymous_user_cannot_upload_print(self):
        image = SimpleUploadedFile(
            "test.gif", self.tiny_gif, content_type="image/gif"
        )
        response = self.client.post(
            self.upload_url,
            {
                "title": "Blocked Print",
                "price": "19.99",
                "stock": 5,
                "type": "photo",
                "image": image,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Print.objects.filter(title="Blocked Print").exists())

    @override_settings(MEDIA_ROOT=tempfile.mkdtemp())
    def test_authenticated_user_can_create_print(self):
        self.client.force_login(self.user)
        image = SimpleUploadedFile(
            "test.gif", self.tiny_gif, content_type="image/gif"
        )
        response = self.client.post(
            self.upload_url,
            {
                "title": "Autumn Print",
                "price": "24.00",
                "stock": 10,
                "type": "photo",
                "is_active": True,
                "image": image,
            },
        )
        self.assertRedirects(response, reverse("photography_gallery"))
        created = Print.objects.get(title="Autumn Print")
        self.assertEqual(created.type, "photo")
        self.assertTrue(created.image)


# ======================================================
# Theme Filter Tests
# ======================================================


class ThemeFilterTest(TestCase):
    def setUp(self):

        self.theme = Theme.objects.create(
            name="Nature",
            slug="nature",
        )

        self.print_obj = Print.objects.create(
            title="Forest",
            type="photo",
            stock=5,
            price=Decimal("10.00"),
        )

        self.print_obj.themes.add(self.theme)

    def test_theme_filter_page_loads(self):

        response = self.client.get(
            reverse("theme_filter"),
            {"theme": "nature"},
        )

        self.assertEqual(response.status_code, 200)

    def test_theme_filter_returns_print(self):

        response = self.client.get(
            reverse("theme_filter"),
            {"theme": "nature"},
        )

        self.assertContains(response, "Forest")


# ======================================================
# Homepage Test
# ======================================================


class HomepageTest(TestCase):
    def test_homepage_loads(self):

        response = self.client.get(reverse("homepage"))

        self.assertEqual(response.status_code, 200)


# ======================================================
# 404 Test
# ======================================================


class Custom404Tests(TestCase):
    def test_nonexistent_url_returns_custom_404_template(self):
        response = self.client.get("/en/this-page-does-not-exist/")
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, "404.html")


# ==========================================================
# Verify robots.txt, sitemap.xml, and custom 404 responses.
# ==========================================================


class SeoAndErrorHandlingTests(TestCase):
    def test_robots_txt_accessible_and_valid(self):
        response = self.client.get("/robots.txt")
        self.assertEqual(response.status_code, 200)
        body = response.content.decode("utf-8").lower()
        self.assertIn("user-agent:", body)
        self.assertIn("sitemap:", body)

    def test_sitemap_xml_accessible_and_well_formed(self):
        response = self.client.get("/sitemap.xml")
        self.assertEqual(response.status_code, 200)
        content_type = response.get("Content-Type", "")
        self.assertTrue(
            content_type.startswith("application/xml")
            or content_type.startswith("text/xml"),
            f"Unexpected Content-Type for sitemap.xml: {content_type}",
        )
        body = response.content.decode("utf-8")
        self.assertIn("<urlset", body)
        self.assertIn("<loc>", body)

    @override_settings(DEBUG=False)
    def test_custom_404_template_on_missing_url(self):
        response = self.client.get("/this-page-does-not-exist-404/")
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, "404.html")
        self.assertContains(response, "Page Not Found", status_code=404)

    @override_settings(DEBUG=False)
    def test_custom_404_on_localized_missing_url(self):
        response = self.client.get("/de/this-page-does-not-exist-404/")
        self.assertIn(response.status_code, (404, 301, 302))
        if response.status_code == 404:
            self.assertTemplateUsed(response, "404.html")


class CheckoutAndOrderRouteTests(TestCase):
    """Verify checkout and order routes resolve under i18n_patterns."""

    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(
            username="testbuyer",
            email="buyer@example.com",
            password="StrongTestPassword123!",
        )

    def test_cart_route_resolves_for_anonymous_user(self):
        with translation.override("en"):
            url = reverse("cart_view")
            response = self.client.get(url)
            self.assertIn(response.status_code, (200, 302))

    def test_order_history_requires_login_or_resolves_when_authenticated(self):
        with translation.override("en"):
            url = reverse("order_history")
            anon_response = self.client.get(url)
            self.assertIn(anon_response.status_code, (200, 302))

            self.client.force_login(self.user)
            auth_response = self.client.get(url)
            self.assertEqual(auth_response.status_code, 200)

    def test_payment_result_routes_do_not_404(self):
        with translation.override("en"):
            for route_name in ("payment_success", "payment_cancel"):
                url = reverse(route_name)
                response = self.client.get(url)
                self.assertNotEqual(
                    response.status_code, 404, f"{url} returned 404."
                )


class AuthAndPermissionTests(TestCase):
    def setUp(self):
        self.user_model = get_user_model()
        self.password = "StrongPass123!"
        self.user = self.user_model.objects.create_user(
            username="member_user",
            email="member@example.com",
            password=self.password,
            is_staff=False,
        )
        self.staff_user = self.user_model.objects.create_user(
            username="staff_user",
            email="staff@example.com",
            password=self.password,
            is_staff=True,
        )

    def test_login_and_logout_flow(self):
        login_url = reverse("login")
        response = self.client.post(
            login_url,
            {"username": self.user.username, "password": self.password},
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn("_auth_user_id", self.client.session)

        logout_url = reverse("logout")
        logout_resp = self.client.post(logout_url)
        self.assertEqual(logout_resp.status_code, 302)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_authenticated_user_redirected_from_login_page(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("login"))
        self.assertEqual(response.status_code, 302)

    def test_registration_creates_non_staff_user(self):
        signup_url = reverse("signup")
        response = self.client.post(
            signup_url,
            {
                "username": "newbuyer",
                "email": "newbuyer@example.com",
                "password1": self.password,
                "password2": self.password,
            },
        )
        self.assertEqual(response.status_code, 302)
        created = self.user_model.objects.filter(username="newbuyer").first()
        self.assertIsNotNone(created)
        self.assertFalse(created.is_staff)
        self.assertFalse(created.is_superuser)

    def test_non_staff_user_cannot_access_staff_upload_view(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("upload_print"))
        self.assertIn(response.status_code, (302, 403))


# ==========================================================
#  Contact Form and Spam Protection Tests
# ==========================================================


class ContactFormAndSpamTests(TestCase):
    def setUp(self):
        self.url = reverse("contact")
        self.valid_payload = {
            "name": "Mary Rose",
            "email": "mary@example.com",
            "message": "Interested in framing options for a botanical print.",
            "website": "",
            "privacy_agree": "on",
            "marketing_consent": "",
        }

    def test_valid_contact_submission_creates_record_and_sends_mail(self):
        response = self.client.post(self.url, self.valid_payload)
        self.assertRedirects(response, reverse("thank_you"))
        self.assertEqual(ContactSubmission.objects.count(), 1)
        submission = ContactSubmission.objects.get()
        self.assertEqual(submission.name, "Mary Rose")
        self.assertEqual(submission.email, "mary@example.com")
        self.assertFalse(submission.marketing_consent)
        self.assertEqual(len(mail.outbox), 2)

    def test_missing_required_fields_rejected(self):
        payload = {
            "name": "",
            "email": "",
            "message": "",
            "privacy_agree": "",
        }
        response = self.client.post(self.url, payload)
        self.assertEqual(response.status_code, 200)
        form = response.context["form"]
        self.assertIn("name", form.errors)
        self.assertIn("email", form.errors)
        self.assertIn("message", form.errors)
        self.assertIn("privacy_agree", form.errors)
        self.assertEqual(ContactSubmission.objects.count(), 0)
        self.assertEqual(len(mail.outbox), 0)

    def test_invalid_email_rejected(self):
        payload = {**self.valid_payload, "email": "not-a-valid-email"}
        response = self.client.post(self.url, payload)
        self.assertEqual(response.status_code, 200)
        self.assertIn("email", response.context["form"].errors)
        self.assertEqual(ContactSubmission.objects.count(), 0)
        self.assertEqual(len(mail.outbox), 0)

    def test_honeypot_field_blocks_spam_submission(self):
        payload = {**self.valid_payload, "website": "https://spam-bot.example"}
        response = self.client.post(self.url, payload)
        self.assertEqual(response.status_code, 200)
        self.assertIn("website", response.context["form"].errors)
        self.assertEqual(ContactSubmission.objects.count(), 0)
        self.assertEqual(len(mail.outbox), 0)

    def test_whitespace_only_name_rejected(self):
        form = ContactForm(data={**self.valid_payload, "name": "   "})
        self.assertFalse(form.is_valid())
        self.assertIn("name", form.errors)
