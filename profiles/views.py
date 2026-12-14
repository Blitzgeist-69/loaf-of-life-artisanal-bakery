# Adapted from Code Institute's Boutique Ado walkthrough

from django.conf import settings
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages

import stripe

from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.core.mail import send_mail
from django.template.loader import render_to_string

from .models import UserProfile
from .forms import UserProfileForm
from collections_app.slots import find_slot, slot_is_bookable, bookable_slots
from discounts.models import DiscountCode
from checkout.models import Order
from discounts.utils import release_code


def get_own_order(request, order_number):
    """The logged-in user's order with this number, or a 404."""
    return get_object_or_404(
        Order, order_number=order_number, user_profile__user=request.user)


@login_required
def profile(request):
    """ Display the user's profile. """
    profile = get_object_or_404(UserProfile, user=request.user)

    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully')
        else:
            messages.error(
                request, 'Update failed. Please ensure the form is valid.')
    else:
        form = UserProfileForm(instance=profile)
    orders = profile.orders.all().order_by('-date')

    template = 'profiles/profile.html'
    context = {
        'form': form,
        'orders': orders,
        'on_profile_page': True,
        'welcome_code': DiscountCode.objects.filter(
            user_profile=profile).first(),
    }

    return render(request, template, context)


@login_required
def order_history(request, order_number):
    """ Show one of the user's orders, with change and cancel options. """
    order = get_own_order(request, order_number)

    can_change = order.can_be_changed()
    slots = []
    if can_change:
        slots = [
            slot for slot in bookable_slots(order.has_cake())
            if slot != order.collection_slot
        ]

    template = 'profiles/order_detail.html'
    context = {
        'order': order,
        'can_change': can_change,
        'cutoff': order.change_cutoff(),
        'slots': slots,
    }

    return render(request, template, context)


@login_required
@require_POST
def change_slot(request, order_number):
    """ Move an order to another collection slot before the cutoff. """
    order = get_own_order(request, order_number)

    if not order.can_be_changed():
        messages.error(request, 'Sorry, this order can no longer be changed.')
        return redirect('order_history', order_number)

    slot = find_slot(request.POST.get('collection_slot'))
    if (slot is None or slot == order.collection_slot
            or not slot_is_bookable(slot, order.has_cake())):
        messages.error(request, (
            'Sorry, that collection time is not available. '
            'Please choose another time.'))
        return redirect('order_history', order_number)

    order.collection_slot = slot
    order.save()
    messages.success(request, f'Your collection time is now {slot}.')
    return redirect('order_history', order_number)


def send_cancellation_email(order):
    """ Tell the customer their order is cancelled and refunded """
    subject = render_to_string(
        'profiles/cancellation_emails/cancellation_email_subject.txt',
        {'order': order}).strip()
    body = render_to_string(
        'profiles/cancellation_emails/cancellation_email_body.txt',
        {'order': order, 'contact_email': settings.DEFAULT_FROM_EMAIL})
    send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [order.email],
              fail_silently=True)


@login_required
@require_POST
def cancel_order(request, order_number):
    """ Cancel an order and refund it in full before the cutoff. """
    order = get_own_order(request, order_number)

    if not order.can_be_changed():
        messages.error(
            request, 'Sorry, this order can no longer be cancelled.')
        return redirect('order_history', order_number)

    stripe.api_key = settings.STRIPE_SECRET_KEY
    try:
        stripe.Refund.create(payment_intent=order.stripe_pid)
    except stripe.error.StripeError:
        messages.error(request, (
            'Sorry, we could not refund your payment just now, so your '
            'order has not been cancelled. Please try again or contact us.'))
        return redirect('order_history', order_number)

    order.status = 'cancelled'
    order.save()
    release_code(order)
    send_cancellation_email(order)
    message = (
        f'Order {order.order_number} has been cancelled. A refund of '
        f'£{order.grand_total} will reach your card in 5 to 10 days.')
    if order.discount_amount:
        message += ' Your welcome code can be used again.'
    messages.success(request, message)
    return redirect('order_history', order_number)
