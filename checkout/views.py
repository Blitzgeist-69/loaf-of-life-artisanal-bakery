# Adapted from Code Institute's Boutique Ado walkthrough

from datetime import datetime, timedelta
from django.shortcuts import render, redirect, reverse, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.conf import settings
from django.http import HttpResponse
from django.db.models import Sum
from django.utils import timezone

from .forms import OrderForm
from .models import Order, OrderLineItem
from products.models import ProductVariant
from profiles.forms import UserProfileForm
from profiles.models import UserProfile
from bag.contexts import bag_contents
from collections_app.slots import (
    bookable_slots, create_missing_slots, find_slot, slot_is_bookable
)
from .utils import create_line_items
from discounts.utils import apply_code_to_order, get_valid_code
from loaf_of_life.decorators import staff_required

import stripe
import json


# Statuses staff can set. Cancelling goes through the customer's refund.
STAFF_STATUSES = ('paid', 'ready', 'collected')


def bag_has_cake(request):
    """True if any line in the session bag is a cake."""
    bag_items = bag_contents(request)['bag_items']
    return any(item['is_cake'] for item in bag_items)


@require_POST
def cache_checkout_data(request):
    """
    Runs just before the card is charged. Checks the chosen
    collection slot, then saves the bag and slot on the Stripe
    payment so the webhook can rebuild the order if needed.
    """
    slot = find_slot(request.POST.get('collection_slot'))
    if slot is None or not slot_is_bookable(slot, bag_has_cake(request)):
        messages.error(request, (
            'Sorry, that collection time is no longer available. '
            'Please choose another time.'))
        return HttpResponse(status=400)

    try:
        pid = request.POST.get('client_secret').split('_secret')[0]
        stripe.api_key = settings.STRIPE_SECRET_KEY
        stripe.PaymentIntent.modify(pid, metadata={
            'bag': json.dumps(request.session.get('bag', {})),
            'save_info': request.POST.get('save_info'),
            'username': request.user,
            'slot': str(slot.id),
            'discount_code': request.session.get('discount_code', ''),
        })
        return HttpResponse(status=200)
    except Exception as e:
        messages.error(request, (
            'Sorry, your payment cannot be processed right now. '
            'Please try again later.'))
        return HttpResponse(content=e, status=400)


def checkout(request):
    stripe_public_key = settings.STRIPE_PUBLIC_KEY
    stripe_secret_key = settings.STRIPE_SECRET_KEY

    bag = request.session.get('bag', {})
    if not bag:
        messages.error(request, "There's nothing in your bag at the moment")
        return redirect(reverse('products'))

    if request.method == 'POST':
        form_data = {
            'full_name': request.POST.get('full_name', ''),
            'email': request.POST.get('email', ''),
            'phone_number': request.POST.get('phone_number', ''),
        }
        order_form = OrderForm(form_data)
        if order_form.is_valid():
            order = order_form.save(commit=False)
            client_secret = request.POST.get('client_secret', '')
            order.stripe_pid = client_secret.split('_secret')[0]
            order.original_bag = json.dumps(bag)
            order.collection_slot = find_slot(
                request.POST.get('collection_slot'))
            order.save()
            try:
                create_line_items(order, bag)
            except (ProductVariant.DoesNotExist, ValueError):
                messages.error(request, (
                    'One of the items in your bag is no longer available. '
                    'Please check your bag and try again.'))
                order.delete()
                return redirect(reverse('view_bag'))

            discount_code = get_valid_code(
                request.user, request.session.get('discount_code'))
            if discount_code:
                apply_code_to_order(order, discount_code)
            request.session.pop('discount_code', None)

            request.session['save_info'] = 'save-info' in request.POST
            return redirect(
                reverse('checkout_success', args=[order.order_number]))

        messages.error(request, (
            'There was an error with your form. '
            'Please double check your information.'))
    else:
        order_form = OrderForm()
        if request.user.is_authenticated:
            profile = UserProfile.objects.filter(user=request.user).first()
            if profile:
                order_form = OrderForm(initial={
                    'full_name': (profile.default_full_name
                                  or request.user.get_full_name()),
                    'email': request.user.email,
                    'phone_number': profile.default_phone_number,
                })

    current_bag = bag_contents(request)
    stripe_total = round(current_bag['grand_total'] * 100)
    stripe.api_key = stripe_secret_key
    intent = stripe.PaymentIntent.create(
        amount=stripe_total,
        currency=settings.STRIPE_CURRENCY,
    )

    if not stripe_public_key:
        messages.warning(request, (
            'Stripe public key is missing. '
            'Did you forget to set it in your environment?'))

    create_missing_slots()
    has_cake = bag_has_cake(request)

    template = 'checkout/checkout.html'
    context = {
        'order_form': order_form,
        'stripe_public_key': stripe_public_key,
        'client_secret': intent.client_secret,
        'slots': bookable_slots(has_cake),
        'has_cake': has_cake,
    }

    return render(request, template, context)


def checkout_success(request, order_number):
    """
    Handle successful checkouts
    """
    save_info = request.session.get('save_info')
    order = get_object_or_404(Order, order_number=order_number)

    if request.user.is_authenticated:
        profile = UserProfile.objects.get(user=request.user)
        # Attach the user's profile to the order
        order.user_profile = profile
        order.save()

        # Save the user's details for next time
        if save_info:
            profile_data = {
                'default_full_name': order.full_name,
                'default_phone_number': order.phone_number,
            }
            user_profile_form = UserProfileForm(
                profile_data, instance=profile)
            if user_profile_form.is_valid():
                user_profile_form.save()

    messages.success(request, (
        f'Order successfully processed! Your order number is '
        f'{order_number}. A confirmation email will be sent to '
        f'{order.email}.'))

    if 'bag' in request.session:
        del request.session['bag']

    template = 'checkout/checkout_success.html'
    context = {
        'order': order,
    }

    return render(request, template, context)


def chosen_day(request):
    """ The day asked for as ?date=YYYY-MM-DD, or today """
    try:
        return datetime.strptime(
            request.GET.get('date', ''), '%Y-%m-%d').date()
    except ValueError:
        return timezone.localdate()


@staff_required
def daily_orders(request):
    """ Staff page: one day's orders and what needs baking """
    day = chosen_day(request)
    orders = (
        Order.objects
        .filter(collection_slot__date=day)
        .exclude(status='cancelled')
        .select_related('collection_slot')
        .prefetch_related('lineitems__variant__product')
        .order_by('collection_slot__start_time', 'date')
    )

    # Add up each product size across the day's orders
    totals = (
        OrderLineItem.objects
        .filter(order__in=orders)
        .values('variant')
        .annotate(total=Sum('quantity'))
    )
    variants = ProductVariant.objects.select_related('product').in_bulk(
        [row['variant'] for row in totals])
    baking_list = [
        {'variant': variants[row['variant']], 'total': row['total']}
        for row in totals
    ]
    baking_list.sort(
        key=lambda row: (row['variant'].product.name, row['variant'].price))

    context = {
        'day': day,
        'previous_day': day - timedelta(days=1),
        'next_day': day + timedelta(days=1),
        'orders': orders,
        'baking_list': baking_list,
    }
    return render(request, 'checkout/daily_orders.html', context)


@staff_required
@require_POST
def update_order_status(request, order_number):
    """ Staff mark an order as ready or collected """
    order = get_object_or_404(Order, order_number=order_number)
    status = request.POST.get('status')

    if order.status == 'cancelled' or status not in STAFF_STATUSES:
        messages.error(request, "That order's status can't be changed here.")
    else:
        order.status = status
        order.save()
        messages.success(request, (
            f'Order {order.order_number[:8]} marked as '
            f'{order.get_status_display().lower()}.'))

    if order.collection_slot:
        day = order.collection_slot.date
    else:
        day = timezone.localdate()
    return redirect(f"{reverse('daily_orders')}?date={day.isoformat()}")
