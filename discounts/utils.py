# Welcome discount code rules for Loaf of Life
import secrets

from django.conf import settings
from django.core.mail import send_mail

from .models import DiscountCode


def new_code():
    """A random code nobody else has, e.g. WELCOME-3F9A2C."""
    while True:
        code = f'WELCOME-{secrets.token_hex(3).upper()}'
        if not DiscountCode.objects.filter(code=code).exists():
            return code


def create_welcome_code(user_profile):
    """
    Give a customer their one welcome code.
    Returns the code and whether it was new.
    """
    return DiscountCode.objects.get_or_create(
        user_profile=user_profile, defaults={'code': new_code()})


def send_welcome_email(discount_code):
    """Email the customer their new code."""
    user = discount_code.user_profile.user
    send_mail(
        'Your Loaf of Life welcome code',
        (f'Hello {user.username},\n\n'
         'Thank you for confirming your email address.\n\n'
         f'Your welcome code is {discount_code.code}. Enter it in your bag '
         f'for {discount_code.percent}% off your first order. It can be '
         'used once, on an order you pay for while logged in.\n\n'
         'Loaf of Life'),
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        fail_silently=True,
    )
