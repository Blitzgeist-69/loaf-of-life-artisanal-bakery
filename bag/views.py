# Adapted from Code Institute's Boutique Ado walkthrough

from django.shortcuts import render, redirect, reverse, HttpResponse, get_object_or_404
from django.contrib import messages
from django.conf import settings

from products.models import Product, ProductVariant
from .utils import make_line_key, clean_message, is_cake, limit_error

# Create your views here.


def view_bag(request):
    """ A View to return the bag contents page """

    return render(request, 'bag/bag.html')


def add_to_bag(request, item_id):
    """ Add a quantity of one size of a product to the bag """

    product = get_object_or_404(Product, pk=item_id)
    variant = get_object_or_404(
        ProductVariant, pk=request.POST.get('variant'), product=product)
    quantity = int(request.POST.get('quantity', 1))
    redirect_url = request.POST.get('redirect_url', reverse('products'))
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
    if quantity < 1:
        messages.error(request, 'Please choose a quantity of at least 1.')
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


def adjust_bag(request, item_id):
    """ Adjust the quantity of the specified product to the specified amount """

    product = get_object_or_404(Product, pk=item_id)
    quantity = int(request.POST.get('quantity'))
    size = None
    if 'product_size' in request.POST:
        size = request.POST['product_size']
    bag = request.session.get('bag', {})

    if size:
        if quantity > 0:
            bag[item_id]['items_by_size'][size] = quantity
            messages.success(request, f"Updated size {size.upper()} {product.name} quantity to {bag[item_id]['items_by_size'][size]}")
        else:
            del bag[item_id]['items_by_size'][size]
            if not bag[item_id]['items_by_size']:
                bag.pop(item_id)
                messages.success(request, f'Removed size {size.upper()} {product.name} from your bag')

    else:
        if quantity > 0:
            bag[item_id] = quantity
            messages.success(request, f'Updated {product.name} quantity to {bag[item_id]}')
        else:
            bag.pop(item_id)
            messages.success(request, f'Removed {product.name} from your bag')

    request.session['bag'] = bag
    return redirect(reverse('view_bag'))

def remove_from_bag(request, item_id):
    """ Remove the item from the shopping bag """

    try:
        product = get_object_or_404(Product, pk=item_id)
        size = None
        if 'product_size' in request.POST:
            size = request.POST['product_size']
        bag = request.session.get('bag', {})

        if size:
            del bag[item_id]['items_by_size'][size]
            if not bag[item_id]['items_by_size']:
                bag.pop(item_id)
            messages.success(request, f'Removed size {size.upper()} {product.name} from your bag')
        else:
            bag.pop(item_id)
            messages.success(request, f'Removed {product.name} from your bag')

        request.session['bag'] = bag
        return HttpResponse(status=200)

    except Exception as e:
        messages.error(request, f'Error removing item: {e}')
        return HttpResponse(status=500)
