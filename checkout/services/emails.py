import logging

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.db import transaction
from django.template.loader import render_to_string
from django.utils import timezone, translation
from django.utils.translation import gettext as _

from checkout.models import Order

logger = logging.getLogger(__name__)


def _resolve_language_code(order: Order) -> str:
    """Resolve a supported language code for the order confirmation email."""
    supported = {code for code, _label in getattr(settings, "LANGUAGES", [])}
    user = getattr(order, "user", None)
    profile_lang = getattr(user, "language", None) if user else None
    if profile_lang and profile_lang in supported:
        return profile_lang
    return settings.LANGUAGE_CODE or "en"


def send_order_confirmation_email(order_id: int) -> bool:
    """
    Send HTML + plain-text order confirmation once for a paid order.
    Returns True if sent, False otherwise.
    """
    with transaction.atomic():
        order = Order.objects.select_for_update().filter(pk=order_id).first()
        if not order or not order.is_paid:
            return False
        if order.confirmation_email_sent_at is not None:
            return False
        if not order.customer_email:
            logger.warning(
                "Order #%s has no customer_email; " 
                "skipping confirmation email.",
                order.id,
            )
            return False

        items = list(order.items.select_related("print").all())
        context = {
            "order": order,
            "items": items,
        }
        language_code = _resolve_language_code(order)

        with translation.override(language_code):
            subject = _("Order Confirmation — Order #%(id)s") % {
                "id": order.id
            }
            text_body = render_to_string(
                "checkout/emails/order_confirmation.txt", context
            )
            html_body = render_to_string(
                "checkout/emails/order_confirmation.html", context
            )

        from_email = (
            getattr(settings, "DEFAULT_FROM_EMAIL", None)
            or getattr(settings, "EMAIL_HOST_USER", None)
            or "noreply@hearthdesign.example"
        )

        msg = EmailMultiAlternatives(
            subject=subject,
            body=text_body,
            from_email=from_email,
            to=[order.customer_email],
        )
        msg.attach_alternative(html_body, "text/html")

        try:
            msg.send(fail_silently=False)
        except Exception:
            logger.exception(
                "Failed to send confirmation email for Order #%s", order.id
            )
            return False

        order.confirmation_email_sent_at = timezone.now()
        order.save(update_fields=["confirmation_email_sent_at"])
        return True
