# Hearth Shop — Automated Testing

### Automated Testing Approach

Automated tests are implemented using Django's built-in testing framework (`django.test.TestCase`) across the project apps, including model checks, view access and cart behavior, theme filtering, and Stripe checkout/webhook security and idempotency invariants.

**Command**

Tests were executed using:

```bash
python manage.py check
python manage.py test --keepdb
ruff check shop/tests.py
```

**Coverage includes:**

- **Models & Constraints:** Model creation, defaults, string representations, and database constraints (such as unique `stripe_session_id`).
- **Cart Behavior:** Cart functionality, quantity clamping to available stock, price snapshotting, and per-user cart isolation.
- **Order Totals & Cleanup:** Order total calculation (`calculate_total()`) and cart cleanup after checkout fulfillment, including cleanup of newly created orders when a cart or order has no items.
- **Access Control:** Authentication redirects on protected cart, checkout, and order routes.
- **Catalog Filtering:** Theme filtering on catalog views.
- **Print Upload & Access Control:** Authentication redirect on protected `upload_print` requests and `Print` creation via `PrintCrudTests` in `shop/tests.py`.
- **Webhook & Checkout Security:** Stripe webhook signature verification, HTTP method enforcement, payment status gating, idempotent event replay, and stock decrement safety.
- **Payment Result Views:** Read-only `payment_success` view behavior (never marking orders paid on redirect alone and hiding orders owned by other users).
- **Order Confirmation Emails:** Multi-alternative (plain-text and HTML) confirmation emails, confirmation_email_sent_at timestamp tracking, idempotent repeat calls, webhook-triggered sending on completed checkouts, and error logging on SMTP failures without marking orders as sent.

---

### Automated Testing Results

**Results**

- 28 tests executed
- 28 tests passed
- 0 failures
- 0 test errors

```text
Found 28 test(s).
Using existing test database for alias 'default'...
System check identified no issues (0 silenced).
....Not Found: /en/cart/remove/151/
..............Bad Request: /checkout/stripe/webhook/
.Method Not Allowed: /checkout/stripe/webhook/
.STRIPE_WEBHOOK_SECRET is not configured.
Internal Server Error: /checkout/stripe/webhook/
........
----------------------------------------------------------------------
Ran 28 tests in 42.637s

OK
Preserving test database for alias 'default'...
```

```text
python manage.py test shop --keepdb
Found 7 test(s).
Using existing test database for alias 'default'...
System check identified no issues (0 silenced).
.......
----------------------------------------------------------------------
Ran 7 tests in 9.610s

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
        self.assertFalse(
            Print.objects.filter(title="Blocked Print").exists()
        )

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
    self.assertEqual(
        self.order.confirmation_email_sent_at, first_timestamp
    )
    self.assertEqual(len(mail.outbox), 1)
```

```python
@patch(
    "checkout.services.emails.EmailMultiAlternatives.send",
    side_effect=SMTPException("SMTP connection refused"),
)
def test_failed_confirmation_email_logged_without_breaking(self, mock_send):
    with self.assertLogs(
        "checkout.services.emails", level="ERROR"
    ) as log_ctx:
        sent = send_order_confirmation_email(self.order.id)

    self.order.refresh_from_db()

    self.assertFalse(sent)
    self.assertIsNone(self.order.confirmation_email_sent_at)
    self.assertEqual(len(mail.outbox), 0)
    self.assertIn(str(self.order.id), "\n".join(log_ctx.output))
```