import tempfile
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Print, Theme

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


