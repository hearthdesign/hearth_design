# Hearth Shop — Automated Testing

### Automated Testing Approach

Automated tests are implemented using Django's built-in testing framework (`django.test.TestCase`) across the project apps, including model checks, view access and cart behavior, theme filtering, and Stripe checkout/webhook security and idempotency invariants.

**Command**

Tests were executed using:

```bash
# Verify Django configuration, models, URLs, and templates
python manage.py check 
# result: System check identified no issues (0 silenced).

# app shop specific tests
python manage.py test shop --keepdb

# Full suite
python manage.py test 

# Run all automated tests (reuses the test database to avoid active-session locks on Neon)
python manage.py test --keepdb 

# Targeted class run e.g.,:
python manage.py test checkout.tests.OrderHistoryTests -v 2

# PEP 8 / style and static lint checks on shop/tests.py (use `ruff check .` for the full repo)
ruff check shop/tests.py
# Result: All checks passed

# Targeted contact tests
python manage.py test shop.tests.ContactFormAndSpamTests --keepdb
# Result: Found 5 test(s).
# System check identified no issues (0 silenced)
# Ran 5 tests in 2.217s
# OK

ruff format .
# Result: 7 files reformatted, 49 files left unchanged

ruff format --check .
# Result: 56 files already formatted

# PEP 8 / style and static lint for the full repo
ruff check .
# Result: All checks passed!

# Django security and production configuration settings
heroku run -a hearth-design -- "python manage.py check --deploy"
# Result: 
# Running python manage.py check --deploy on ⬢ hearth-design... up, run.9417
# System check identified no issues (0 silenced).

# Confirm migrations, compiled translations, and static files are applied on Heroku
heroku run -a hearth-design -- "python manage.py migrate --noinput && python manage.py compilemessages && python manage.py collectstatic --noinput"

```

**Coverage by Test Suite includes:**

- **Cart, Stock & Checkout** (checkout.tests — CartAndStockTests, OrderAndCheckoutTests):
  - **Models & Constraints:** Cart, cart item, print, and theme creation, default values, string representations, unpaid initial order creation, and database constraints such as unique stripe_session_id values and race/integrity handling.
  - **Cart & Order Totals:** Adding items to cart with stock clamping, price snapshotting, per-user cart item isolation, order total calculation (calculate_total()), cart clearing after checkout fulfillment, and deleting newly created empty orders when a cart or order has no items.
  - **Checkout Session Fulfillment (handle_checkout_session):** Links orders to the authenticated buyer via client_reference_id, fulfills once idempotently, clamps concurrent oversold stock cleanly to 0 via Greatest(), and ignores unknown users or empty carts.
  - **Payment Result Views:** Keeps payment_success read-only (never marking orders paid on redirect alone) and prevents exposing or attaching another user's order.
  
- **Order History (checkout.tests — OrderHistoryTests):**
  - Enforces authentication with a 302 redirect to login for unauthenticated requests.
  - Enforces strict user=request.user ownership so users see only their own orders and never see another user's orders or unlinked user=None records.
  - Renders order ID, created date, total price, line items, and Paid vs. Pending status; displays review links only for Paid orders and omits them for Pending orders; handles empty order history cleanly.
   
- **Order Confirmation Emails (checkout.tests — OrderConfirmationEmailTests, OrderConfirmationEmailFailureTests):** 
  - Sends multi-alternative (plain-text and HTML) confirmation emails on completed checkout webhooks, verifies expected English template content, tracks confirmation_email_sent_at for idempotent repeat calls, and logs SMTP/delivery failures without marking orders as sent or breaking fulfillment.
  
- **Stripe Webhook Endpoint (checkout.tests — StripeWebhookEndpointTests):** 
  - Enforces POST (405 for non-POST), validates webhook signatures and payloads (400 on invalid input), returns 500 when STRIPE_WEBHOOK_SECRET is missing, ignores unpaid session statuses, and deduplicates replayed paid events.
  
- **Access Control, Catalog, Pages, SEO & Error Handling (shop.tests, pages.tests):** 
  - Verifies authentication redirects on protected cart, checkout, order history, and `upload_print` routes (including staff-only upload checks and `Print` creation via `PrintCrudTests`), plus Print creation via PrintCrudTests.
  - Tests homepage loading, theme filtering on catalog views, cart/order/payment route resolution, custom 404 rendering on default and localized paths (/en/..., /de/...), and robots.txt / sitemap.xml availability and validity.
  
- **Contact Form, Spam Protection, Access Control, Catalog, Pages, SEO & Error Handling (shop.tests, pages.tests):**
  - Tests ContactFormAndSpamTests (shop.tests): valid contact submission creating ContactSubmission and sending admin/confirmation emails, required field validation, invalid email rejection, privacy notice requirement, and honeypot (website) spam rejection without writing records or sending mail.
  - Verifies access protection on cart, checkout, order history, and upload_print routes (@staff_member_required), plus Print creation via PrintCrudTests.
  - Tests homepage loading, theme filtering on catalog views, cart/order/payment route resolution, custom 404 rendering on default and localized paths (/en/..., /de/...), and robots.txt / sitemap.xml availability and validity.

- **Localization Catalogs & Code Quality (.po / .mo & ruff check .):**
  - Validates .po/.mo catalogs across all supported locales (en, de, es, fr, it, ja, pt, zh_Hans) for preserved python-format placeholders (%(name)s) and escaped newlines/multiline strings.
  - Verifies Python linting with ruff check . (including replacing unused loop/tuple variables with _ and using %(name)s formatting instead of f-strings inside _()).

---

### Automated Testing Results

**Results**

´´´text
python manage.py test --keepdb
Found 50 test(s).
Using existing test database for alias 'default'...
System check identified no issues (0 silenced).
....Not Found: /en/cart/remove/331/
.................Bad Request: /checkout/stripe/webhook/
.Method Not Allowed: /checkout/stripe/webhook/
.STRIPE_WEBHOOK_SECRET is not configured.
Internal Server Error: /checkout/stripe/webhook/
..........Not Found: /en/this-page-does-not-exist/
.....Not Found: /de/this-page-does-not-exist-404/
.Not Found: /this-page-does-not-exist-404/
......
----------------------------------------------------------------------
Ran 50 tests in 66.990s

OK
Preserving test database for alias 'default'...
**Note on test count:** Full-project run (python manage.py test --keepdb): Shows 50 tests across the entire project (from the prior full run before adding the latest auth/staff tests; re-run after adding the final tests to get the new total).
    **Test Scope Note:** `python manage.py test --keepdb` runs the entire project suite (**50 tests**), whereas `python manage.py test shop --keepdb` runs only the `shop` app suite (**24 tests**). 
```

```text
Found 24 test(s).
Using existing test database for alias 'default'...
System check identified no issues (0 silenced).
............Not Found: /en/this-page-does-not-exist/
.....Not Found: /de/this-page-does-not-exist-404/
.Not Found: /this-page-does-not-exist-404/
......
----------------------------------------------------------------------
Ran 24 tests in 23.547s

OK
Preserving test database for alias 'default'...
```

```text
ruff check .
All checks passed!
```

**Note**

A Neon PostgreSQL connection remains attached to the temporary
test database during teardown, preventing automatic deletion of
`test_neondb`.

This appears to be related to active local development sessions or Neon connection pooling.

This occurs after successful test execution and
does not affect test results.

Adding `PrintCrudTests` in `shop/tests.py` extends coverage to print upload permissions and creation; 
re-run `python manage.py test --keepdb` to record the updated total test count.

---

### Example: Model Test

The following test verifies successful creation of a `Theme` object.

```python
class ThemeModelTest(TestCase):
    def test_theme_creation(self):

        theme = Theme.objects.create(
            name="Nature",
            slug="nature",
        )

        self.assertEqual(theme.name, "Nature")
        self.assertEqual(theme.slug, "nature")
```

---

### Example: Theme Filter Test

The following test verifies that theme filtering returns the expected artwork.

```python
def test_theme_filter_returns_print(self):

    response = self.client.get(
        reverse("theme_filter"),
        {"theme": "nature"},
    )

    self.assertContains(response, "Forest")
```

---

### Example: Print Upload & Access Test

Verifies that unauthenticated requests to `upload_print` redirect without creating a `Print`, and authenticated users can create a `Print` record (`shop/tests.py`).

```python
import tempfile
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Print, Theme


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

    def test_authenticated_user_can_create_print(self):
        self.client.force_login(self.user)
        with tempfile.TemporaryDirectory() as tmp_media:
            with override_settings(MEDIA_ROOT=tmp_media):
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
```

---

### Example: Authentication Test

Verifies that unauthenticated requests to protected checkout views such as `cart_view` redirect instead of exposing cart state (`checkout/tests.py` — `CartAndStockTests`).

```python
def test_cart_requires_login(self):
    self.client.logout()
    response = self.client.get(reverse("cart_view"))
    self.assertEqual(response.status_code, 302)
```
---

### Example: Cart Test
Verifies that Cart and CartItem instances can be created for a user and produce a readable string representation (checkout/tests.py — CartAndStockTests).

```python
def test_cart_and_cartitem_creation_and_str(self):
    cart = Cart.objects.create(user=self.user)
    item = CartItem.objects.create(
        cart=cart,
        print=self.print_item,
        quantity=2,
        price_at_time=self.print_item.price,
    )
    self.assertEqual(cart.user, self.user)
    self.assertEqual(item.quantity, 2)
    self.assertIn(self.print_item.title, str(item))
```

---

### Example: Order Test
Verifies that new Order records start unpaid (is_paid=False) and calculate_total() sums associated OrderItem line items accurately (checkout/tests.py — OrderAndCheckoutTests).

```python
    def test_order_starts_unpaid_and_calculates_total(self):
    order = Order.objects.create(
        user=self.user,
        customer_name="User",
        customer_email=self.user.email,
    )
    order_item = OrderItem.objects.create(
        order=order,
        print=self.print_item,
        quantity=2,
        price=Decimal("30.00"),
    )
    self.assertEqual(order_item.quantity, 2)
    self.assertFalse(order.is_paid)
    self.assertEqual(order.calculate_total(), Decimal("60.00"))
```

---

### Example: Stripe Webhook and Checkout Tests

Validates checkout and Stripe webhook handling in checkout/tests.py (OrderAndCheckoutTests, StripeWebhookEndpointTests):

- Creating a Stripe Checkout Session redirects without creating a paid order or clearing the cart (test_checkout_session_creates_stripe_session_without_marking_paid)
- Fulfilling a completed session creates a paid order, decrements product stock, clears the cart, and deduplicates duplicate session_id / event replays (test_handle_checkout_session_fulfills_once_and_clears_cart, test_webhook_fulfills_paid_event_and_deduplicates_replay)
- Unknown users, empty carts, and unpaid checkout sessions are ignored without creating orders or changing stock
- Invalid or tampered Stripe signatures (400), non-POST requests (405), and missing STRIPE_WEBHOOK_SECRET (500) are rejected
- payment_success remains read-only and hides orders owned by other users (test_payment_success_view_read_only_and_hides_foreign_order)

### Example: Webhook Fulfills Once and Clears Cart

Verifies that handle_checkout_session() marks the order paid, decrements stock once, clears the user's cart, and remains idempotent on duplicate deliveries (checkout/tests.py — OrderAndCheckoutTests).

```python
def test_handle_checkout_session_fulfills_once_and_clears_cart(self):
    session_payload = {
        "id": "cs_fulfill_once",
        "client_reference_id": str(self.user.id),
        "currency": "eur",
        "amount_total": 6000,
    }

    order = handle_checkout_session(session_payload, event_id="evt_1")
    self.assertIsNotNone(order)
    self.assertTrue(order.is_paid)
    self.assertEqual(order.total_price, Decimal("60.00"))

    self.print_item.refresh_from_db()
    self.assertEqual(self.print_item.stock, 3)
    self.assertFalse(CartItem.objects.filter(cart=self.cart).exists())

    handle_checkout_session(session_payload, event_id="evt_1_dup")
    self.assertEqual(
        Order.objects.filter(stripe_session_id="cs_fulfill_once").count(),
        1,
    )
```

### Example: Order Confirmation Email Tests

Verifies that order confirmation emails are delivered reliably, deduplicated across repeated calls, triggered from completed Stripe checkouts, and logged cleanly on transport errors (checkout/tests.py — OrderConfirmationEmailTests, OrderConfirmationEmailFailureTests).

```python
def test_confirmation_email_is_idempotent_when_already_sent(self):
    with translation.override("en"):
        first_result = send_order_confirmation_email(self.order.id)
        self.order.refresh_from_db()
        first_timestamp = self.order.confirmation_email_sent_at

        second_result = send_order_confirmation_email(self.order.id)
        self.order.refresh_from_db()

    self.assertTrue(first_result)
    self.assertFalse(second_result)
    self.assertEqual(self.order.confirmation_email_sent_at, first_timestamp)
    self.assertEqual(len(mail.outbox), 1)
```

```python
@patch(
    "checkout.services.emails.EmailMultiAlternatives.send",
    side_effect=SMTPException("SMTP connection refused"),
)
def test_failed_confirmation_email_logged_without_breaking(self, mock_send):
    with self.assertLogs("checkout.services.emails", level="ERROR") as log_ctx:
        sent = send_order_confirmation_email(self.order.id)

    self.order.refresh_from_db()

    self.assertFalse(sent)
    self.assertIsNone(self.order.confirmation_email_sent_at)
    self.assertEqual(len(mail.outbox), 0)
    self.assertIn(str(self.order.id), "\n".join(log_ctx.output))
```

---

