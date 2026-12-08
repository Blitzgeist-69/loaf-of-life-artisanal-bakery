# Adapted from Code Institute's Boutique Ado walkthrough

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST

from .models import UserProfile
from .forms import UserProfileForm
from collections_app.slots import find_slot, slot_is_bookable

from checkout.models import Order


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
        'on_profile_page': True
    }

    return render(request, template, context)


@login_required
def order_history(request, order_number):
    """ Show one of the logged-in user's own past orders. """
    order = get_own_order(request, order_number)

    messages.info(request, (
        f'This is a past confirmation for order number {order_number}. '
        'A confirmation email was sent on the order date.'
    ))

    template = 'checkout/checkout_success.html'
    context = {
        'order': order,
        'from_profile': True,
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
