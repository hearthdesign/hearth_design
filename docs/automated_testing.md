# Hearth Shop — Automated Testing

### Automated Testing Approach

Automated tests are implemented using Django's built-in testing framework (`django.test.TestCase`) across the project apps, including model checks, view access and cart behavior, theme filtering, and Stripe checkout/webhook security and idempotency invariants.

**Command**

Tests were executed using:

```bash
# Model validation issues, URL routing errors, broken template tags/loaders, missing app configuration, and security misconfigurations
python manage.py check 
# result: System check identified no issues (0 silenced).

# app shop specific tests
python manage.py test shop --keepdb

# Full suite
python manage.py test 

# Fast local iteration with existing test DB
python manage.py test --keepdb 

# Targeted class run e.g.,:
python manage.py test checkout.tests.OrderHistoryTests -v 2

# PEP 8 / style and static lint checks on shop/tests.py (use `ruff check .` for the full repo)
ruff check shop/tests.py
# Result: All checks passed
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
  
- **Localization Catalogs & Code Quality (.po / .mo & ruff check .):**
  - Validates .po/.mo catalogs across all supported locales (en, de, es, fr, it, ja, pt, zh_Hans) for preserved python-format placeholders (%(name)s) and escaped newlines/multiline strings.
  - Verifies Python linting with ruff check . (including replacing unused loop/tuple variables with _ and using %(name)s formatting instead of f-strings inside _()).

---

### Automated Testing Results

**Results**

´´´text
python manage.py test --keepdb
Found 45 test(s).
Using existing test database for alias 'default'...
System check identified no issues (0 silenced).
....Not Found: /en/cart/remove/301/
.................Bad Request: /checkout/stripe/webhook/
.Method Not Allowed: /checkout/stripe/webhook/
.STRIPE_WEBHOOK_SECRET is not configured.
Internal Server Error: /checkout/stripe/webhook/
..........Not Found: /en/this-page-does-not-exist/
.....Not Found: /de/this-page-does-not-exist-404/
.Not Found: /this-page-does-not-exist-404/
......
----------------------------------------------------------------------
Ran 45 tests in 62.590s

OK
Preserving test database for alias 'default'...
**Note on test count:** Full-project run (python manage.py test --keepdb): Shows 45 tests across the entire project (from the prior full run before adding the latest auth/staff tests; re-run after adding the final tests to get the new total).
**Test Scope Note:** `python manage.py test --keepdb` runs the full project suite (**45 tests** in the recorded run prior to the latest auth/staff test additions), whereas `python manage.py test shop --keepdb` runs only the `shop` app suite (**19 tests**). Once the latest tests are added, re-run `python manage.py test --keepdb` to record the updated project total.
```

```text
python manage.py test shop --keepdb
Found 19 test(s).
Using existing test database for alias 'default'...
System check identified no issues (0 silenced)
----------------------------------------------------------------------
Ran 19 tests in 20.810s # All tests passed
OK
Preserving test database for alias 'default'...
```

```text
ruff check shop/tests.py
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

## Example: Model Test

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

## Example: Theme Filter Test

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

## Example: Print Upload & Access Test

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

## Example: Authentication Test

The following test verifies access protection for authenticated pages.

```python
def test_cart_requires_login(self):

    response = self.client.get(reverse("cart_view"))

    self.assertEqual(response.status_code, 302)
```

---

## Example: Cart Test

The following test verifies that cart items can be created and associated with a user.

```python
def test_cart_item_creation(self):

    cart = Cart.objects.create(user=self.user)

    item = CartItem.objects.create(
        cart=cart,
        print=self.print_obj,
        quantity=2,
        price_at_time=self.print_obj.price,
    )

    self.assertEqual(item.quantity, 2)
```

---

## Example: Order Test

The following test verifies successful order creation.

```python
def test_order_creation(self):

    order = Order.objects.create(
        customer_name="John Doe",
        customer_email="john@example.com",
        total_price=Decimal("35.00"),
    )

    self.assertIsNotNone(order.id)
    self.assertFalse(order.is_paid)
```

---

## Example: Stripe Webhook and Checkout Tests

Validates the checkout workflow and Stripe webhook processing across these invariants:

- Successful Stripe checkout creates an order and decrements stock
- Orders are marked as paid after webhook fulfillment
- Duplicate webhook events do not create duplicate orders or double-decrement stock
- Unpaid checkout sessions, unknown users, and empty carts are safely ignored without leaving orphaned orders
- Invalid or tampered Stripe signatures (`400`), non-`POST` requests (`405`), and missing webhook secrets (`500`) are rejected
- Shopping carts are cleared after successful checkout
- Order totals are calculated correctly
- The `payment_success` view remains read-only and hides orders owned by other users

### Example: Webhook Creates Order

The following test verifies that a completed Stripe checkout session creates a paid order, records order items, and decrements product stock.

```python
def test_handle_checkout_session_creates_order_and_decrements_stock(self):

    order = handle_checkout_session(session, event_id="evt_paid_1")

    self.assertIsNotNone(order)
    self.assertTrue(order.is_paid)
```

### Example: Duplicate Order Prevention

The following test verifies that repeated webhook events do not generate duplicate orders.

```python
def test_webhook_does_not_create_duplicate_orders(self):

    handle_checkout_session(session)

    handle_checkout_session(session)

    self.assertEqual(Order.objects.count(), 1)
```

### Example: Cart Cleanup After Checkout

The following test confirms that cart contents are removed after a successful order is created.

```python
def test_cart_is_cleared_after_checkout(self):

    handle_checkout_session(session)

    self.assertEqual(cart.cartitem_set.count(), 0)
```

### Example: Order Total Validation

The following test verifies accurate calculation of order totals based on associated `OrderItem` records.

```python
def test_order_total_calculation(self):

    self.assertEqual(order.calculate_total(), Decimal("70.00"))
```

---

## Order Confirmation Email Tests

Verifies that order confirmation emails are delivered reliably, deduplicated across repeated calls, triggered from completed Stripe checkouts, and logged cleanly on transport errors.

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