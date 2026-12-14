# Welcome discount code rules for Loaf of Life
from django.utils import timezone
from decimal import Decimal, ROUND_HALF_UP
import secrets

from django.conf import settings
from django.core.mail import send_mail

from .models import DiscountCode


def new_code():
    """ A random code nobody else has, e.g. WELCOME-3F9A2C. """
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
    """ Email the customer their new code."""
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


def get_valid_code(user, code_text):
    """ The user's own unused code matching this text, or None. """
    if user is None or not user.is_authenticated or not code_text:
        return None
    return DiscountCode.objects.filter(
        user_profile__user=user,
        code__iexact=code_text.strip(),
        used=False,
    ).first()


def discount_for(total, discount_code):
    """ The money off a total, rounded to the nearest penny. """
    if discount_code is None:
        return Decimal('0.00')
    discount = total * discount_code.percent / Decimal('100')
    return discount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)


def apply_code_to_order(order, discount_code):
    """Take the discount off a paid order and use up the code."""
    order.discount_amount = discount_for(order.order_total, discount_code)
    order.update_total()
    discount_code.used = True
    discount_code.used_at = timezone.now()
    discount_code.order = order
    discount_code.save()


def release_code(order):
    """Give back a welcome code used on an order that's been cancelled."""
    DiscountCode.objects.filter(order=order).update(
        used=False, used_at=None, order=None)
