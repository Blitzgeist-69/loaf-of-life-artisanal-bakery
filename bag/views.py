# Adapted from Code Institute's Boutique Ado walkthrough

from django.shortcuts import render, redirect, reverse, get_object_or_404
from django.contrib import messages
from django.conf import settings
from django.http import HttpResponse
from django.views.decorators.http import require_POST

from discounts.utils import get_valid_code
from products.models import Product, ProductVariant
from .utils import make_line_key, clean_message, is_cake, limit_error

# Create your views here.


def view_bag(request):
    """ A view to return the bag contents page """

    return render(request, 'bag/bag.html')


@require_POST
def add_to_bag(request, item_id):
    """ Add a quantity of one size of a product to the bag """

    product = get_object_or_404(Product, pk=item_id)
    variant = get_object_or_404(
        ProductVariant, pk=request.POST.get('variant'), product=product)
    quantity = int(request.POST.get('quantity', 1))
    redirect_url = request.POST.get('redirect_url', reverse('products'))

    if quantity < 1:
        messages.error(request, 'Please choose a quantity of at least 1.')
        return redirect(redirect_url)

    if is_cake(variant):
        sliced = False
        message = clean_message(request.POST.get('iced_message'))
    else:
        sliced = request.POST.get('sliced') == 'yes'
        message = ''

    if len(message) > settings.MAX_MESSAGE_LENGTH:
        messages.error(
            request,
            f'Iced messages can be up to {settings.MAX_MESSAGE_LENGTH} '
            'characters.'
        )
        return redirect(redirect_url)

    bag = request.session.get('bag', {})
    key = make_line_key(variant.id, sliced, message)
    new_quantity = bag.get(key, 0) + quantity

    error = limit_error(bag, key, new_quantity)
    if error:
        messages.error(request, error)
        return redirect(redirect_url)

    bag[key] = new_quantity
    request.session['bag'] = bag
    messages.success(request, f'Added {variant} to your bag')
    return redirect(redirect_url)


@require_POST
def adjust_bag(request):
    """ Change the quantity of one bag line; 0 removes it """

    bag = request.session.get('bag', {})
    key = request.POST.get('line_key', '')
    if key not in bag:
        messages.error(request, 'That item is no longer in your bag.')
        return redirect(reverse('view_bag'))

    quantity = int(request.POST.get('quantity', 0))
    if quantity > 0:
        error = limit_error(bag, key, quantity)
        if error:
            messages.error(request, error)
            return redirect(reverse('view_bag'))
        bag[key] = quantity
        messages.success(request, 'Updated your bag')
    else:
        bag.pop(key)
        messages.success(request, 'Removed the item from your bag')

    request.session['bag'] = bag
    return redirect(reverse('view_bag'))


@require_POST
def remove_from_bag(request):
    """ Remove one line from the bag """

    bag = request.session.get('bag', {})
    key = request.POST.get('line_key', '')
    if key in bag:
        bag.pop(key)
        request.session['bag'] = bag
        messages.success(request, 'Removed the item from your bag')
    return HttpResponse(status=200)


@require_POST
def apply_discount(request):
    """ Check a welcome code and remember it for this bag """
    if not request.user.is_authenticated:
        messages.error(request, 'Please log in to use your welcome code.')
        return redirect(reverse('view_bag'))

    discount_code = get_valid_code(
        request.user, request.POST.get('discount_code', ''))
    if discount_code is None:
        messages.error(request, (
            "That code isn't valid for your account or has already "
            'been used.'))
    else:
        request.session['discount_code'] = discount_code.code
        messages.success(request, (
            f'{discount_code.percent}% welcome discount applied.'))
    return redirect(reverse('view_bag'))


@require_POST
def remove_discount(request):
    """ Take the welcome code off the bag """
    request.session.pop('discount_code', None)
    messages.success(request, 'Welcome code removed.')
    return redirect(reverse('view_bag'))
