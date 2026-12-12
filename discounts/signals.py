from allauth.account.signals import email_confirmed
from django.dispatch import receiver

from .utils import create_welcome_code, send_welcome_email


@receiver(email_confirmed)
def give_welcome_code(sender, request, email_address, **kwargs):
    """Create and email a welcome code when a customer confirms."""
    discount_code, created = create_welcome_code(
        email_address.user.userprofile)
    if created:
        send_welcome_email(discount_code)
