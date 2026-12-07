# shop views

import hashlib
import logging
from urllib.parse import urlsplit

from django.conf import settings
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.core.mail import send_mail
from django.core.paginator import Paginator  # For pagination
from django.db import transaction
from django.http import HttpResponseRedirect, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, translate_url
from django.utils import timezone, translation
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext_lazy as _
from django.views.decorators.http import require_http_methods
from django.views.generic import TemplateView

from checkout.models import Cart, OrderItem

from .forms import (
    AccountDeleteForm,
    ContactForm,
    CustomSignupForm,
    PrintForm,
    ReviewForm,
)

from shop.models import Print, Review

# Import all models
from .models import ContactSubmission, Print, Theme

logger = logging.getLogger(__name__)

DELETE_ATTEMPT_LIMIT = 5
DELETE_ATTEMPT_WINDOW_SECONDS = 900  # 15 minutes


def _get_client_ip(request):
    forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "unknown")


# ==========================================
#               HOMEPAGE
# ==========================================

def homepage(request):
    # Get filters from query string
    print_type = request.GET.get("type")  # 'illustration' or 'photo'
    theme_slug = request.GET.get("theme")

    # Base queryset: active prints
    prints = Print.objects.filter(
        is_active=True,
        stock__gt=0,
    ).order_by("-date")

    # Filter by category type if provided
    if print_type in ["illustration", "photo"]:
        prints = prints.filter(type=print_type)

    # Filter by theme if provided
    theme = None
    if theme_slug:
        theme = Theme.objects.filter(slug=theme_slug).first()
        if theme:
            prints = prints.filter(themes=theme)

    # Paginate results
    paginator = Paginator(prints, 12)  # 12 prints per page
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "shop/homepage.html",
        {
            "page_obj": page_obj,
            "category": print_type,
            "theme": theme,
            "login_url": reverse("login"),
        },
    )


# ==========================================
#               UPLOAD PRINT
# ==========================================

@staff_member_required
def upload_print(request):
    if request.method == "POST":
        form = PrintForm(request.POST, request.FILES)
        if form.is_valid():
            print_obj = form.save(commit=False)

            # Set today's date automatically
            print_obj.date = timezone.now().date()

            print_obj.save()
            form.save_m2m()

            # Redirect based on type
            if print_obj.type == "photo":
                return redirect("photography_gallery")

            elif print_obj.type == "illustration":
                return redirect("illustration_gallery")

    else:
        form = PrintForm()

    return render(request, "shop/upload.html", {"form": form})


# ==========================================
#          ILLUSTRATION GALLERY
# ==========================================

def illustration_gallery(request):
    prints = Print.objects.filter(
        type="illustration",
        stock__gt=0,
        is_active=True,
    ).order_by("-date")

    paginator = Paginator(prints, 20)

    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "shop/illustration_gallery.html",
        {
            "page_obj": page_obj,
            "category": "illustration",
            "theme": None,
            "review_form": ReviewForm(),
        },
    )


# ==========================================
#         PHOTOGRAPHY GALLERY
# ==========================================

def photography_gallery(request):
    prints = Print.objects.filter(
        type="photo",
        stock__gt=0,
        is_active=True,
    ).order_by("-date")

    paginator = Paginator(prints, 20)

    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "shop/photography_gallery.html",
        {
            "page_obj": page_obj,
            "category": "photo",
            "theme": None,
            "review_form": ReviewForm(),
        },
    )


# ==========================================
#          THEME FILTER
# ==========================================
# with optional print type

def theme_filter(request):
    slug = request.GET.get("theme")

    if not slug:
        return redirect("homepage")

    # 'illustration' or 'photo'
    print_type = request.GET.get("type")

    # If it's missing, redirect to the homepage
    theme = get_object_or_404(Theme, slug=slug)

    # Base queryset
    prints = Print.objects.filter(
        themes=theme,
        stock__gt=0,
        is_active=True,
    )

    # Decide which queryset to use based on print type
    if print_type == "illustration":
        prints = prints.filter(type="illustration")
        template = "shop/illustration_gallery.html"

    elif print_type == "photo":
        prints = prints.filter(type="photo")
        template = "shop/photography_gallery.html"

    else:
        # If no print type is specified, return all active prints
        # belonging to the selected theme (combine both)
        template = "shop/themed_gallery.html"

    prints = prints.order_by("-date")

    # Paginate results
    paginator = Paginator(prints, 20)  # 20 items per page

    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        template,
        {
            "page_obj": page_obj,
            "theme": theme,
            "selected_theme": theme,
            "print_type": print_type,
            "category": print_type,
            "review_form": ReviewForm(),
        },
    )


# ==========================================
#              REVIEWS
# ==========================================
# ADD REVIEWS

@login_required  # Ensures only logged-in users can leave reviews
def add_review(request, print_id):
    """ 
    Allow authenticated customers to submit a review only if:
    - the artwork has been purchased
    - the order has been paid
    - the customer has not already reviewed it
    """
    print_item = get_object_or_404(
        Print,
        id=print_id,
        is_active=True,
        )
    # Prevent reviews from users who never purchased the artwork
    has_purchased = OrderItem.objects.filter(
        order__user=request.user,
        order__is_paid=True,
        print=print_item,
    ).exists()

    if not has_purchased:
        messages.error(
            request,
            _(
                "You can only review artwork you have purchased."
            ),
        )
        return redirect(request.META.get("HTTP_REFERER", "/"))

    # Duplicate review protection
    existing_review = Review.objects.filter(
        print_item=print_item,
        user=request.user,
    ).exists()

    if existing_review:
        messages.warning(
            request,
            _(
                "You have already reviewed this artwork."
            ),
        )
        return redirect(request.META.get("HTTP_REFERER", "/"))
    
    if request.method == "POST":
        form = ReviewForm(request.POST)

        # Honeypot spam protection
        if request.POST.get("website"):
            messages.error(
                request,
                _("Spam detection triggered.")
            )
            return redirect(request.META.get("HTTP_REFERER", "/"))


        if form.is_valid():
            # Create the review object but don't save to DB yet
            review = form.save(commit=False)

            # Attach the print item and the currently logged-in user
            review.print_item = print_item
            review.user = request.user

            # Now save it permanently to the database
            review.save()

            messages.success(
                request,
                _("Thank you for your review.")
            )
            # Redirect back to the page from which the review was submitted
            return redirect(
                request.META.get("HTTP_REFERER", "/")
            )

        errors = []

        if "rating" in form.errors:
            errors.append(
                _("Please select a rating.")
            )

        if "comment" in form.errors:
            errors.append(
                _("Please write a review comment.")
            )

        if errors:
            messages.error(
                request,
                " ".join(errors)
            )
        else:
            messages.error(
                request,
                _("Please correct the errors below.")
            )

        return redirect(
            request.META.get("HTTP_REFERER", "/")
        )

    return redirect(
        request.META.get("HTTP_REFERER", "/")
    )

# GET REVIEWS
def get_reviews(request, print_id):

    print_item = get_object_or_404(
        Print,
        id=print_id,
    )

    reviews = print_item.reviews.select_related(
        "user"
    )

    data = []

    for review in reviews:

        can_edit = (
            request.user.is_authenticated
            and review.user == request.user
        )

        data.append({
            "id": review.id,
            "rating": review.rating,
            "comment": review.comment,
            "author": (
                review.user.username
                if review.user
                else _("Anonymous")
            ),
            "can_edit": can_edit,
            "is_owner": can_edit,
        })

    return JsonResponse(
        {"reviews": data}
    )

# EDIT REVIEWS

@login_required
def edit_review(
    request, 
    review_id
):
    """
    Allow users to edit only their own reviews.
    """
    review = get_object_or_404(
        Review,
        id=review_id,
        user=request.user,
    )

    if request.method == "POST":
        # Honeypot protection
        if request.POST.get("website"):
            messages.error(
                request,
                _("Spam detection triggered.")
            )

            return redirect(
                request.META.get(
                    "HTTP_REFERER",
                    "/"
                )
            )

        form = ReviewForm(
            request.POST, 
            instance=review
            )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                _("Your review has been updated.")
            )

            return redirect(
                request.META.get(
                    "HTTP_REFERER",
                    "/"
                )
            )

        errors = []

        if "rating" in form.errors:
            errors.append(
                _("Please select a rating.")
            )
        
        if "comment" in form.errors:
            errors.append(
                _("Please write a review comment.")
            )
        
        if errors:
            messages.error(
                request,
                " ".join(errors)
            )
        else:
            messages.error(
                request,
                _("Please correct the errors below.")
            )

        return redirect(
            request.META.get(
                "HTTP_REFERER",
                "/"
            )
        )

    return redirect(
        request.META.get(
            "HTTP_REFERER",
            "/"
        )
    )

# DELETE REVIEWS

@login_required
def delete_review(request, review_id):
    """
    Allow users to delete only their own reviews.
    """
    review = get_object_or_404(
        Review,
        id=review_id,
        user=request.user,
    )

    if request.method == "POST":
        review.delete()

        messages.success(
            request,
            _("Your review has been deleted.")
        )

        return redirect(
            request.META.get(
                "HTTP_REFERER",
                "/"
            )
        )

    return redirect(
        request.META.get(
            "HTTP_REFERER",
            "/"
        )
    )

# ==========================================
#              SET LANGUAGE
# ==========================================

def custom_set_language(request):
    """
    Custom language switcher view that safely handles i18n URL prefixes,
    cookie persistence, query strings, and open-redirect checks.
    """
    # Read target redirect path from POST or GET, defaulting to root "/"
    raw_next = request.POST.get("next") or request.GET.get("next") or "/"

    # Reject external or unsafe redirect targets to prevent open redirects
    if not url_has_allowed_host_and_scheme(
        url=raw_next,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        raw_next = "/"

    lang_code = request.POST.get("language") or request.GET.get("language")
    valid_langs = [lang[0] for lang in settings.LANGUAGES]

    if lang_code in valid_langs:
        # Activate the requested language for the current request/response
        # cycle
        translation.activate(lang_code)

        # Split path and query string so prefix stripping only inspects the
        # path
        split_url = urlsplit(raw_next)
        path_only = split_url.path or "/"

        # Strip any existing language prefix case-insensitively (e.g., '/ja/',
        # '/zh-hans/')
        for lang in valid_langs:
            prefix = f"/{lang.lower()}/"
            if path_only.lower().startswith(prefix):
                path_only = "/" + path_only[len(prefix) :]
                break
            if path_only.lower() == f"/{lang.lower()}":
                path_only = "/"
                break

        # Translate the stripped path into the target language's URL pattern
        translated_path = translate_url(path_only, lang_code)
        url_lang_prefix = lang_code.lower()
        clean_tail = path_only if path_only != "/" else "/"

        if not translated_path:
            # Avoid guessing an unverified prefixed sub-path like /en/shop/
            translated_path = (
                f"/{url_lang_prefix}/"
                if lang_code != settings.LANGUAGE_CODE
                else "/"
            )
        elif translated_path == "/" and lang_code != settings.LANGUAGE_CODE:
            translated_path = f"/{url_lang_prefix}{clean_tail}"

        # Reattach original query parameters if present
        redirect_to = (
            f"{translated_path}?{split_url.query}"
            if split_url.query
            else translated_path
        )

        # Persist language in the official Django cookie using project cookie
        # settings
        response = HttpResponseRedirect(redirect_to)
        response.set_cookie(
            settings.LANGUAGE_COOKIE_NAME,
            lang_code,
            max_age=settings.LANGUAGE_COOKIE_AGE,
            path=settings.LANGUAGE_COOKIE_PATH,
            domain=settings.LANGUAGE_COOKIE_DOMAIN,
            secure=settings.LANGUAGE_COOKIE_SECURE,
            httponly=settings.LANGUAGE_COOKIE_HTTPONLY,
            samesite=settings.LANGUAGE_COOKIE_SAMESITE,
        )
        return response

    # Fallback redirect if no valid language code was submitted
    return HttpResponseRedirect("/")


# ==========================================
#             CONTACT FORM
# ==========================================

def _get_contact_recipient():
    return getattr(
        settings,
        "CONTACT_RECIPIENT_EMAIL",
        getattr(settings, "DEFAULT_FROM_EMAIL", "noreply@hearth.design"),
    )

def contact_view(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            ip = _get_client_ip(request)
            user_agent = request.META.get("HTTP_USER_AGENT", "")
            ip_hash = hashlib.sha256(ip.encode()).hexdigest()

            ContactSubmission.objects.create(
                name=form.cleaned_data["name"],
                email=form.cleaned_data["email"],
                message=form.cleaned_data["message"],
                ip_hash=ip_hash,
                user_agent=user_agent,
                submitted_at=timezone.now(),
                marketing_consent=form.cleaned_data.get(
                    "marketing_consent", False
                ),
            )

            sender_email = getattr(
                settings, "DEFAULT_FROM_EMAIL", "noreply@hearth.design"
            )
            recipient_email = _get_contact_recipient()

            send_mail(
                subject=_("New Contact Form Submission from %(name)s")
                % {"name": form.cleaned_data["name"]},
                message=_(
                    "From: %(name)s <%(email)s>\n\n%(message)s"
                )
                % {
                    "name": form.cleaned_data["name"],
                    "email": form.cleaned_data["email"],
                    "message": form.cleaned_data["message"],
                },
                from_email=sender_email,
                recipient_list=[recipient_email],
                fail_silently=False,
            )

            confirmation_subject = _(
                "Thank you for contacting Hearth Design"
            )
            confirmation_body = _(
                "Hi %(name)s,\n\n"
                "Thank you for reaching out to us. "
                "We've received your message and will get back to you "
                "shortly.\n\n"
                "Best regards,\n"
                "Hearth Design Team"
            ) % {"name": form.cleaned_data["name"]}
            send_mail(
                subject=confirmation_subject,
                message=confirmation_body,
                from_email=sender_email,
                recipient_list=[form.cleaned_data["email"]],
                fail_silently=False,
            )

            messages.success(
                request,
                _(
                    "Thank you for your message. We have received your "
                    "enquiry."
                ),
            )
            return redirect("thank_you")
    else:
        form = ContactForm()
    return render(request, "shop/contact.html", {"form": form})


# ==========================================
#          CONTACT RESPONSE
# ==========================================

def thank_you(request):
    return render(request, "shop/thank_you.html")


# ==========================================
#              SIGNUP
# ==========================================

def signup(request):
    if request.user.is_authenticated:
        return redirect("homepage")
    if request.method == "POST":
        form = CustomSignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            send_mail(
                subject="Welcome to Hearth Shop!",
                message=f"Thank you for signing up, {user.username}.",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )
            return redirect("login")
    else:
        form = CustomSignupForm()
    return render(request, "registration/signup.html", {"form": form})


# ==========================================
#              DELETE ACCOUNT
# ==========================================

@login_required
@require_http_methods(["GET", "POST"])
def delete_account(request):
    if request.user.is_staff or request.user.is_superuser:
        messages.error(
            request,
            _(
                "Staff and administrator accounts cannot be deleted through "
                "this self-service form."
            ),
        )
        return redirect("homepage")

    cache_key = f"delete_account_attempts:user:{request.user.pk}"
    attempts = cache.get(cache_key, 0)

    if request.method == "POST":
        if attempts >= DELETE_ATTEMPT_LIMIT:
            messages.error(
                request,
                _(
                    "Too many account deletion attempts. Please wait a few "
                    "minutes and try again."
                ),
            )
            return render(
                request,
                "shop/delete_account.html",
                {"form": AccountDeleteForm(user=request.user)},
            )

        form = AccountDeleteForm(request.POST, user=request.user)
        if form.is_valid():
            user = request.user
            deleted_user_id = user.pk
            client_ip = _get_client_ip(request)

            with transaction.atomic():
                Cart.objects.filter(user=user).delete()
                logout(request)
                user.delete()

            cache.delete(cache_key)
            logger.info(
                "Account deleted: user_id=%s ip=%s",
                deleted_user_id,
                client_ip,
            )
            messages.success(
                request,
                _("Your account has been permanently deleted."),
            )
            return redirect("homepage")

        cache.set(
            cache_key, attempts + 1, timeout=DELETE_ATTEMPT_WINDOW_SECONDS
        )
    else:
        form = AccountDeleteForm(user=request.user)

    return render(request, "registration/delete_account.html", {"form": form})


# ==========================================
#          FOOTER LINKS
# ==========================================

# Terms of Service
def terms_of_service(request):
    return render(request, "shop/terms.html")


# Private Policy
def privacy_policy(request):
    return render(request, "shop/privacy_policy.html")


# robots.txt
class RobotsTxtView(TemplateView):
    template_name = "robots.txt"
