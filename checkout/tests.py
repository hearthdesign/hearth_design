"""
Automated test suite for the checkout app.

Verifies cart ownership and stock clamping, order model integrity and
totals, Stripe Checkout Session creation vs. webhook-driven order
fulfillment, HMAC signature verification, idempotent replay handling,
read-only result views, and order confirmation email behavior.
"""

import json
from decimal import Decimal
from smtplib import SMTPException
from unittest.mock import patch

import stripe
from django.contrib.auth import get_user_model
from django.core import mail
from django.db import IntegrityError
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone, translation

from checkout.models import Cart, CartItem, Order, OrderItem
from checkout.services.emails import send_order_confirmation_email
from checkout.services.webhooks import handle_checkout_session
from shop.models import Print

User = get_user_model()


class CartAndStockTests(TestCase):
    """Verify cart auth, str output, stock clamping, and user isolation."""

    def setUp(self):
        self.user = User.objects.create_user(
            username="tester",
            email="tester@example.com",
            password="password123",
        )
        self.other_user = User.objects.create_user(
            username="other",
            email="other@example.com",
            password="password123",
        )
        self.print_item = Print.objects.create(
            title="Coastal Print",
            type="photo",
            stock=4,
            price=Decimal("25.00"),
        )
        self.client.login(username="tester", password="password123")

    def test_cart_requires_login(self):
        # Anonymous requests to cart must redirect instead of exposing state.
        self.client.logout()
        response = self.client.get(reverse("cart_view"))
        self.assertEqual(response.status_code, 302)

    def test_logged_in_user_can_access_cart(self):
        # Authenticated users can load their cart page with HTTP 200.
        response = self.client.get(reverse("cart_view"))
        self.assertEqual(response.status_code, 200)

    def test_cart_and_cartitem_creation_and_str(self):
        # Verify cart creation, item creation, and human-readable __str__.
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

    def test_add_to_cart_clamps_to_available_stock(self):
        # Requested quantities above stock clamp to stock and snapshot price.
        response = self.client.post(
            reverse("add_to_cart"),
            data={
                "print_id": str(self.print_item.id),
                "quantity": "99",
            },
        )
        self.assertEqual(response.status_code, 302)
        cart_item = CartItem.objects.get(
            cart__user=self.user, print=self.print_item
        )
        self.assertEqual(cart_item.quantity, 4)
        self.assertEqual(cart_item.price_at_time, Decimal("25.00"))

    def test_user_cannot_modify_another_users_cart_item(self):
        # Cart mutations are scoped by owner so users cannot touch others.
        other_cart = Cart.objects.create(user=self.other_user)
        other_item = CartItem.objects.create(
            cart=other_cart,
            print=self.print_item,
            quantity=1,
            price_at_time=self.print_item.price,
        )
        response = self.client.post(
            reverse("remove_from_cart", args=[other_item.id])
        )
        self.assertEqual(response.status_code, 404)
        self.assertTrue(CartItem.objects.filter(id=other_item.id).exists())


class OrderAndCheckoutTests(TestCase):
    """Verify order rules, session uniqueness, and checkout fulfillment."""

    def setUp(self):
        self.user = User.objects.create_user(
            username="User",
            email="User@example.com",
            password="password123",
        )
        self.other_user = User.objects.create_user(
            username="outsider",
            email="outsider@example.com",
            password="password123",
        )
        self.print_item = Print.objects.create(
            title="Forest Illustration",
            type="illustration",
            stock=5,
            price=Decimal("30.00"),
        )
        self.cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(
            cart=self.cart,
            print=self.print_item,
            quantity=2,
            price_at_time=self.print_item.price,
        )

    def test_order_starts_unpaid_and_calculates_total(self):
        # Orders default to unpaid and sum line items accurately.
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

    def test_duplicate_stripe_session_id_raises_integrity_error(self):
        # Unique stripe_session_id prevents duplicate orders per session.
        Order.objects.create(
            user=self.user,
            customer_name="User",
            customer_email=self.user.email,
            stripe_session_id="cs_unique_test_1",
            total_price=Decimal("30.00"),
        )
        with self.assertRaises(IntegrityError):
            Order.objects.create(
                user=self.user,
                customer_name="User",
                customer_email=self.user.email,
                stripe_session_id="cs_unique_test_1",
                total_price=Decimal("30.00"),
            )

    def test_checkout_session_creates_stripe_session_without_marking_paid(
        self,
    ):
        # Starting checkout redirects without creating a paid order or clearing
        # the cart;
        self.client.login(username="User", password="password123")

        class DummySession:
            url = "https://checkout.stripe.com/pay/cs_test_session"

        with patch(
            "checkout.views.stripe.checkout.Session.create",
            return_value=DummySession(),
        ) as mock_create:
            response = self.client.post(reverse("create_checkout_session"))

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], DummySession.url)
        mock_create.assert_called_once()
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(CartItem.objects.filter(cart=self.cart).count(), 1)

    def test_payment_success_view_read_only_and_hides_foreign_order(self):
        # Success view never marks orders paid and blocks other users.
        unpaid_order = Order.objects.create(
            user=self.user,
            customer_name="User",
            customer_email=self.user.email,
            stripe_session_id="cs_owner_session",
            total_price=Decimal("60.00"),
            is_paid=False,
        )
        self.client.login(username="User", password="password123")
        own_resp = self.client.get(
            reverse("payment_success"), {"session_id": "cs_owner_session"}
        )
        self.assertEqual(own_resp.status_code, 200)
        unpaid_order.refresh_from_db()
        self.assertFalse(unpaid_order.is_paid)

        self.client.login(username="outsider", password="password123")
        foreign_resp = self.client.get(
            reverse("payment_success"), {"session_id": "cs_owner_session"}
        )
        self.assertEqual(foreign_resp.status_code, 200)
        self.assertIsNone(foreign_resp.context["order"])

    def test_handle_checkout_session_fulfills_once_and_clears_cart(self):
        # Fulfillment creates a paid order, decrements stock once, and clears
        # the cart; duplicate session_id calls are idempotent.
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
        self.assertEqual(
            Order.objects.filter(stripe_session_id="cs_fulfill_once").count(),
            1,
        )

        self.print_item.refresh_from_db()
        self.assertEqual(self.print_item.stock, 3)
        self.assertFalse(CartItem.objects.filter(cart=self.cart).exists())

        handle_checkout_session(session_payload, event_id="evt_1_dup")
        self.print_item.refresh_from_db()
        self.assertEqual(self.print_item.stock, 3)
        self.assertEqual(
            Order.objects.filter(stripe_session_id="cs_fulfill_once").count(),
            1,
        )

    def test_handle_checkout_session_ignores_unknown_user_and_empty_cart(
        self,
    ):
        # Unknown users or empty carts must not create orders or change stock.
        before_count = Order.objects.count()
        self.print_item.refresh_from_db()
        before_stock = self.print_item.stock

        result_unknown_user = handle_checkout_session(
            {
                "id": "cs_unknown_user",
                "client_reference_id": "999999",
            },
            event_id="evt_unknown_user",
        )
        self.assertIsNone(result_unknown_user)
        self.assertEqual(Order.objects.count(), before_count)
        self.print_item.refresh_from_db()
        self.assertEqual(self.print_item.stock, before_stock)

        empty_user = User.objects.create_user(
            username="emptycart",
            email="empty@example.com",
            password="password123",
        )
        result_empty_cart = handle_checkout_session(
            {
                "id": "cs_empty_cart",
                "client_reference_id": str(empty_user.id),
            },
            event_id="evt_empty_cart",
        )
        self.assertIsNone(result_empty_cart)
        self.assertEqual(Order.objects.count(), before_count)
        self.print_item.refresh_from_db()
        self.assertEqual(self.print_item.stock, before_stock)


@override_settings(STRIPE_WEBHOOK_SECRET="whsec_test_secret")
class StripeWebhookEndpointTests(TestCase):
    """Verify webhook HTTP methods, signatures, gating, and replay safety."""

    def setUp(self):
        # Endpoint sits outside i18n_patterns so POSTs skip locale redirects.
        self.webhook_url = reverse("stripe-webhook")
        self.user = User.objects.create_user(
            username="webhook_User",
            email="webhook_User@example.com",
            password="password123",
        )
        self.print_item = Print.objects.create(
            title="Alpine Print",
            type="photo",
            stock=6,
            price=Decimal("45.00"),
        )
        self.cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(
            cart=self.cart,
            print=self.print_item,
            quantity=1,
            price_at_time=self.print_item.price,
        )

    def test_webhook_rejects_non_post(self):
        response = self.client.get(self.webhook_url)
        self.assertEqual(response.status_code, 405)

    def test_webhook_rejects_invalid_signature_with_400(self):
        # Invalid signatures must return 400 without touching orders or stock.
        with patch(
            "checkout.services.webhooks.stripe.Webhook.construct_event",
            side_effect=stripe.error.SignatureVerificationError(
                "Invalid sig", "sig"
            ),
        ):
            response = self.client.post(
                self.webhook_url,
                data=json.dumps({"id": "evt_bad_sig"}),
                content_type="application/json",
                HTTP_STRIPE_SIGNATURE="t=1,v1=invalid",
            )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Order.objects.count(), 0)

    def test_webhook_ignores_unpaid_session_status(self):
        # Unpaid sessions return 200 without fulfilling or decrementing stock.
        event = {
            "id": "evt_unpaid_session",
            "type": "checkout.session.completed",
            "data": {
                "object": {
                    "id": "cs_unpaid_1",
                    "client_reference_id": str(self.user.id),
                    "payment_status": "unpaid",
                }
            },
        }
        with patch(
            "checkout.services.webhooks.stripe.Webhook.construct_event",
            return_value=event,
        ):
            response = self.client.post(
                self.webhook_url,
                data=json.dumps(event),
                content_type="application/json",
                HTTP_STRIPE_SIGNATURE="t=1,v1=valid",
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Order.objects.count(), 0)
        self.print_item.refresh_from_db()
        self.assertEqual(self.print_item.stock, 6)

    def test_webhook_fulfills_paid_event_and_deduplicates_replay(self):
        # Paid events fulfill once and duplicate deliveries do not 
        # double-deduct.
        event = {
            "id": "evt_paid_1",
            "type": "checkout.session.completed",
            "data": {
                "object": {
                    "id": "cs_paid_1",
                    "client_reference_id": str(self.user.id),
                    "payment_status": "paid",
                    "currency": "eur",
                    "amount_total": 4500,
                }
            },
        }
        with patch(
            "checkout.services.webhooks.stripe.Webhook.construct_event",
            return_value=event,
        ):
            first = self.client.post(
                self.webhook_url,
                data=json.dumps(event),
                content_type="application/json",
                HTTP_STRIPE_SIGNATURE="t=1,v1=valid",
            )
            second = self.client.post(
                self.webhook_url,
                data=json.dumps(event),
                content_type="application/json",
                HTTP_STRIPE_SIGNATURE="t=1,v1=valid",
            )

        self.assertEqual(first.status_code, 200)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(
            Order.objects.filter(stripe_session_id="cs_paid_1").count(), 1
        )
        order = Order.objects.get(stripe_session_id="cs_paid_1")
        self.assertTrue(order.is_paid)
        self.print_item.refresh_from_db()
        self.assertEqual(self.print_item.stock, 5)
        self.assertFalse(CartItem.objects.filter(cart=self.cart).exists())

    @override_settings(STRIPE_WEBHOOK_SECRET="")
    def test_webhook_returns_500_when_secret_missing(self):
        # Missing webhook secret returns 500 so Stripe retries once fixed.
        response = self.client.post(
            self.webhook_url,
            data="{}",
            content_type="application/json",
            HTTP_STRIPE_SIGNATURE="t=1,v1=valid",
        )
        self.assertEqual(response.status_code, 500)


class OrderConfirmationEmailFailureTests(TestCase):
    """Verify email delivery errors are logged without blocking orders."""

    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(
            username="User",
            email="User@example.com",
            password="testpassword123",
        )
        self.order = Order.objects.create(
            user=self.user,
            customer_name="Mario User",
            customer_email="User@example.com",
            stripe_session_id="cs_test_12345",
            total_price=Decimal("45.00"),
            is_paid=True,
        )

    @patch(
        "checkout.services.emails.EmailMultiAlternatives.send",
        side_effect=SMTPException("SMTP connection refused"),
    )
    def test_failed_confirmation_email_logged_without_breaking(
        self, mock_send
    ):
        with self.assertLogs(
            "checkout.services.emails", level="ERROR"
        ) as log_ctx:
            sent = send_order_confirmation_email(self.order.id)

        self.order.refresh_from_db()

        self.assertFalse(sent)
        self.assertIsNone(self.order.confirmation_email_sent_at)
        self.assertEqual(len(mail.outbox), 0)
        mock_send.assert_called_once()

        combined_logs = "\n".join(log_ctx.output)
        self.assertIn(str(self.order.id), combined_logs)
        self.assertIn("SMTP connection refused", combined_logs)


class OrderConfirmationEmailTests(TestCase):
    """Verify confirmation email sending, idempotency, and content."""

    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(
            username="User",
            email="User@example.com",
            password="testpassword123",
        )
        self.print_obj = Print.objects.create(
            title="Mandrill",
            price=Decimal("25.00"),
        )
        self.order = Order.objects.create(
            user=self.user,
            customer_name="Mario",
            customer_email="User@example.com",
            stripe_session_id="cs_test_abc123",
            total_price=Decimal("50.00"),
            is_paid=True,
        )
        OrderItem.objects.create(
            order=self.order,
            print=self.print_obj,
            quantity=2,
            price=Decimal("25.00"),
        )

    def test_sends_confirmation_email_and_sets_timestamp(self):
        with translation.override("en"):
            sent = send_order_confirmation_email(self.order.id)

        self.order.refresh_from_db()

        self.assertTrue(sent)
        self.assertIsNotNone(self.order.confirmation_email_sent_at)
        self.assertEqual(len(mail.outbox), 1)

        message = mail.outbox[0]
        self.assertEqual(message.to, ["User@example.com"])
        self.assertIn(f"#{self.order.id}", message.subject)
        self.assertIn(str(self.order.id), message.body)
        self.assertIn("cs_test_abc123", message.body)
        self.assertIn("Mandrill", message.body)
        self.assertIn("50.00", message.body)

        html_bodies = [
            content
            for content, mimetype in message.alternatives
            if mimetype == "text/html"
        ]
        self.assertEqual(len(html_bodies), 1)
        self.assertIn(f"#{self.order.id}", html_bodies[0])
        self.assertIn("Mandrill", html_bodies[0])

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

    def test_confirmation_email_renders_expected_english_content(self):
        with translation.override("en"):
            sent = send_order_confirmation_email(self.order.id)

        self.assertTrue(sent)
        self.assertEqual(len(mail.outbox), 1)

        message = mail.outbox[0]
        self.assertIn("Order Confirmation", message.subject)
        self.assertIn("Thank you for your order", message.body)

        html_bodies = [
            content
            for content, mimetype in message.alternatives
            if mimetype == "text/html"
        ]
        self.assertEqual(len(html_bodies), 1)
        self.assertIn("Total Paid:", html_bodies[0])

    @override_settings(STRIPE_WEBHOOK_SECRET="whsec_test_secret")
    @patch("checkout.services.webhooks.send_order_confirmation_email")
    @patch("checkout.services.webhooks.stripe.Webhook.construct_event")
    def test_webhook_triggers_confirmation_email_on_completed_checkout(
        self, mock_construct_event, mock_send_email
    ):
        cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(
            cart=cart,
            print=self.print_obj,
            quantity=1,
            price_at_time=Decimal("25.00"),
        )
        mock_send_email.return_value = True
        event = {
            "id": "evt_test_123",
            "type": "checkout.session.completed",
            "data": {
                "object": {
                    "id": "cs_test_webhook_001",
                    "payment_status": "paid",
                    "client_reference_id": str(self.user.id),
                    "amount_total": 2500,
                    "currency": "eur",
                }
            },
        }
        mock_construct_event.return_value = event

        response = self.client.post(
            "/checkout/stripe/webhook/",
            data="{}",
            content_type="application/json",
            HTTP_STRIPE_SIGNATURE="t=1,v1=fake",
        )

        self.assertEqual(response.status_code, 200)
        created_order = Order.objects.get(
            stripe_session_id="cs_test_webhook_001"
        )
        mock_send_email.assert_called_once_with(created_order.id)


class OrderHistoryTests(TestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(
            username="alice",
            email="alice@example.com",
            password="Password123!",
        )
        self.user_b = User.objects.create_user(
            username="bob", email="bob@example.com", password="Password123!"
        )
        self.print_item = Print.objects.create(
            title="Forest Hearth",
            price=Decimal("25.00"),
            stock=5,
        )
        self.url = reverse("order_history")

    def test_unauthenticated_user_redirected_to_login(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response["Location"])

    def test_user_sees_only_own_orders_and_fields_rendered(self):
        paid_order = Order.objects.create(
            user=self.user_a,
            customer_name="Alice",
            customer_email=self.user_a.email,
            total_price=Decimal("50.00"),
            is_paid=True,
            stripe_session_id="cs_test_alice_paid",
        )
        OrderItem.objects.create(
            order=paid_order,
            print=self.print_item,
            quantity=2,
            price=Decimal("25.00"),
        )

        other_order = Order.objects.create(
            user=self.user_b,
            customer_name="Bob",
            customer_email=self.user_b.email,
            total_price=Decimal("99.00"),
            is_paid=True,
            stripe_session_id="cs_test_bob_123",
        )

        unlinked_order = Order.objects.create(
            user=None,
            customer_name="Legacy Alice",
            customer_email=self.user_a.email,
            total_price=Decimal("75.00"),
            is_paid=True,
            stripe_session_id="cs_test_unlinked_alice",
        )

        self.client.force_login(self.user_a)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f"Order #{paid_order.id}")
        self.assertContains(response, "50.00")
        self.assertContains(response, "Paid")
        self.assertContains(response, "Forest Hearth")
        self.assertContains(
            response,
            timezone.localtime(paid_order.created_at).strftime("%Y-%m-%d"),
        )

        self.assertNotContains(response, f"Order #{other_order.id}")
        self.assertNotContains(response, "99.00")
        self.assertNotContains(response, f"Order #{unlinked_order.id}")
        self.assertNotContains(response, "75.00")

    def test_pending_order_hides_review_link_and_shows_pending_status(self):
        pending_order = Order.objects.create(
            user=self.user_a,
            customer_name="Alice",
            customer_email=self.user_a.email,
            total_price=Decimal("25.00"),
            is_paid=False,
        )
        OrderItem.objects.create(
            order=pending_order,
            print=self.print_item,
            quantity=1,
            price=Decimal("25.00"),
        )

        self.client.force_login(self.user_a)
        response = self.client.get(self.url)

        self.assertContains(response, "Pending")
        self.assertNotContains(
            response, reverse("add_review", args=[self.print_item.id])
        )
