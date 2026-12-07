# shop/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _

from .models import Print, Review


class PrintForm(forms.ModelForm):
    class Meta:
        model = Print
        fields = [
            "title",
            "image",
            "price",
            "type",
            "stock",
            "themes",
            "category",
            "description",
        ]


class ContactForm(forms.Form):
    name = forms.CharField(
        max_length=100,
        label=_("Name"),
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": _("Your name")}
        ),
    )
    email = forms.EmailField(
        label=_("Email"),
        widget=forms.EmailInput(
            attrs={"class": "form-control", "placeholder": _("Your email")}
        ),
    )
    message = forms.CharField(
        label=_("Message"),
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "placeholder": _("Your message"),
                "rows": 5,
            }
        ),
    )
    website = forms.CharField(
        required=False,
        widget=forms.TextInput(
            attrs={"autocomplete": "off", "tabindex": "-1"}
        ),
    )
    privacy_agree = forms.BooleanField(
        label=_("I have read and agree to the Privacy Notice"),
        required=True,
    )
    marketing_consent = forms.BooleanField(
        label=_(
            "I would like to receive updates about new art, offers, "
            "and newsletters"
        ),
        required=False,
    )

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if not name:
            raise forms.ValidationError(_("Please enter your name."))
        return name

    def clean_website(self):
        website = self.cleaned_data.get("website", "").strip()
        if website:
            raise forms.ValidationError(_("Spam detected."))
        return website


print("REVIEW FIELDS:")
print([field.name for field in Review._meta.fields])


class ReviewForm(forms.ModelForm):
    # Honeypot field: real users won't see or fill this out
    website = forms.CharField(
        required=False,
        widget=forms.TextInput(
            attrs={"autocomplete": "off", "tabindex": "-1"}
        ),
    )

    class Meta:
        model = Review
        fields = ["rating", "comment"]
        widgets = {
            "rating": forms.RadioSelect(),
            "comment": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Write your thoughts on this print...",
                }
            ),
        }

    def clean_website(self):
        """If a bot fills out this hidden field, throw a validation error."""
        website = self.cleaned_data.get("website")
        if website:
            raise forms.ValidationError("Spam detected.")
        return website


class CustomSignupForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Email")

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")


class AccountDeleteForm(forms.Form):
    current_password = forms.CharField(
        label=_("Current Password"),
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "autocomplete": "current-password",
                "placeholder": _("Enter your current password"),
            }
        ),
    )
    confirm_deletion = forms.BooleanField(
        label=_(
            "I understand that deleting my account is permanent and "
            "cannot be undone."
        ),
        required=True,
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
    )

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)
        if self.is_bound:
            if self["current_password"].errors:
                self.fields["current_password"].widget.attrs.update(
                    {
                        "aria-invalid": "true",
                        "aria-describedby": "current-password-error",
                    }
                )
            if self["confirm_deletion"].errors:
                self.fields["confirm_deletion"].widget.attrs.update(
                    {
                        "aria-invalid": "true",
                        "aria-describedby": "confirm-deletion-error",
                    }
                )

    def clean_current_password(self):
        password = self.cleaned_data.get("current_password")
        if not self.user or not self.user.check_password(password):
            raise forms.ValidationError(_("Incorrect password."))
        return password
