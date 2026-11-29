"""
Automated test suite for the checkout app.

Verifies cart ownership and stock clamping, order model integrity and totals,
Stripe Checkout Session creation vs. webhook-driven order fulfillment, HMAC
signature verification, idempotent replay handling, and read-only result views.
"""

import json
from decimal import Decimal
from unittest.mock import patch

import stripe
from django.contrib.auth import get_user_model
from django.db import IntegrityError
from django.test import TestCase, override_settings
from django.urls import reverse

from checkout.models import Cart, CartItem, Order, OrderItem
from checkout.services.webhooks import handle_checkout_session
from shop.models import Print

User = get_user_model()


class CartAndStockTests(TestCase):
    """Verify authentication requirements, model string formatting, stock limits, and cart isolation."""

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
        # Unauthenticated requests to the cart must redirect rather than expose cart state.
        self.client.logout()
        response = self.client.get(reverse("cart_view"))
        self.assertEqual(response.status_code, 302)

    def test_logged_in_user_can_access_cart(self):
        # Authenticated users can load their cart page with HTTP 200.
        response = self.client.get(reverse("cart_view"))
        self.assertEqual(response.status_code, 200)

    def test_cart_and_cartitem_creation_and_str(self):
        # Verify cart creation, item creation, and human-readable __str__ output.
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
        # Quantities exceeding available stock are clamped and snapshot the print's price.
        response = self.client.post(
            reverse("add_to_cart"),
            data={"print_id": str(self.print_item.id), "quantity": "99"},
        )
        self.assertEqual(response.status_code, 302)
        cart_item = CartItem.objects.get(cart__user=self.user, print=self.print_item)
        self.assertEqual(cart_item.quantity, 4)
        self.assertEqual(cart_item.price_at_time, Decimal("25.00"))

    def test_user_cannot_modify_another_users_cart_item(self):
        # Cart mutations are scoped by cart__user so users cannot remove another user's items.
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
    """Verify order model rules, session uniqueness, checkout boundaries, and fulfillment logic."""

    def setUp(self):
        self.user = User.objects.create_user(
            username="buyer",
            email="buyer@example.com",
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
        # Orders default to unpaid (is_paid=False) and sum line items accurately.
        order = Order.objects.create(
            user=self.user,
            customer_name="buyer",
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
        # Unique stripe_session_id prevents duplicate order creation for the same checkout session.
        Order.objects.create(
            user=self.user,
            customer_name="buyer",
            customer_email=self.user.email,
            stripe_session_id="cs_unique_test_1",
            total_price=Decimal("30.00"),
        )
        with self.assertRaises(IntegrityError):
            Order.objects.create(
                user=self.user,
                customer_name="buyer",
                customer_email=self.user.email,
                stripe_session_id="cs_unique_test_1",
                total_price=Decimal("30.00"),
            )

    def test_checkout_session_creates_stripe_session_without_marking_paid(self):
        # Starting checkout redirects to Stripe without creating a paid order or clearing the cart.
        self.client.login(username="buyer", password="password123")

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

    def test_payment_success_view_does_not_mark_order_paid_and_hides_foreign_order(self):
        # Success redirect is read-only: visiting it never marks an unpaid order paid,
        # and other users cannot view an order by guessing session_id.
        unpaid_order = Order.objects.create(
            user=self.user,
            customer_name="buyer",
            customer_email=self.user.email,
            stripe_session_id="cs_owner_session",
            total_price=Decimal("60.00"),
            is_paid=False,
        )
        self.client.login(username="buyer", password="password123")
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

    def test_handle_checkout_session_fulfills_once_decrements_stock_and_clears_cart(self):
        # Fulfillment creates a paid order, decrements stock once, and clears the cart;
        # duplicate calls for the same session_id are idempotent.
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
            Order.objects.filter(stripe_session_id="cs_fulfill_once").count(), 1
        )

        self.print_item.refresh_from_db()
        self.assertEqual(self.print_item.stock, 3)
        self.assertFalse(CartItem.objects.filter(cart=self.cart).exists())

        handle_checkout_session(session_payload, event_id="evt_1_dup")
        self.print_item.refresh_from_db()
        self.assertEqual(self.print_item.stock, 3)
        self.assertEqual(
            Order.objects.filter(stripe_session_id="cs_fulfill_once").count(), 1
        )

def test_handle_checkout_session_ignores_unknown_user_and_empty_cart(self):
        # Unknown users or carts with no items must not create orders or alter stock.
        before_count = Order.objects.count()
        self.print_obj.refresh_from_db()
        before_stock = self.print_obj.stock

        result_unknown_user = handle_checkout_session(
            {"id": "cs_unknown_user", "client_reference_id": "999999"},
            event_id="evt_unknown_user",
        )
        self.assertIsNone(result_unknown_user)
        self.assertEqual(Order.objects.count(), before_count)
        self.print_obj.refresh_from_db()
        self.assertEqual(self.print_obj.stock, before_stock)

        empty_user = User.objects.create_user(
            username="emptycart",
            email="empty@example.com",
            password="password123",
        )
        result_empty_cart = handle_checkout_session(
            {"id": "cs_empty_cart", "client_reference_id": str(empty_user.id)},
            event_id="evt_empty_cart",
        )
        self.assertIsNone(result_empty_cart)
        self.assertEqual(Order.objects.count(), before_count)
        self.print_obj.refresh_from_db()
        self.assertEqual(self.print_obj.stock, before_stock)

@override_settings(STRIPE_WEBHOOK_SECRET="whsec_test_secret")
class StripeWebhookEndpointTests(TestCase):
    """Verify webhook HTTP methods, signature checks, payment gating, and replay safety."""

    def setUp(self):
        # Webhook endpoint lives outside i18n_patterns so Stripe POSTs never hit locale redirects.
        self.webhook_url = reverse("stripe-webhook")
        self.user = User.objects.create_user(
            username="webhook_buyer",
            email="webhook_buyer@example.com",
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
        # Invalid signatures must return HTTP 400 and leave orders and stock untouched.
        with patch(
            "checkout.services.webhooks.stripe.Webhook.construct_event",
            side_effect=stripe.error.SignatureVerificationError("Invalid sig", "sig"),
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
        # Unpaid checkout sessions return 200 without marking orders paid or decrementing stock.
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
        # Paid events fulfill once and duplicate event deliveries do not double-deduct stock.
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
        # Missing STRIPE_WEBHOOK_SECRET returns 500 so Stripe retries once configured.
        response = self.client.post(
            self.webhook_url,
            data="{}",
            content_type="application/json",
            HTTP_STRIPE_SIGNATURE="t=1,v1=valid",
        )
        self.assertEqual(response.status_code, 500)