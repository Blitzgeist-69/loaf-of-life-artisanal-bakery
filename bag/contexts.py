# Adapted from Code Institute's Boutique Ado walkthrough
from decimal import Decimal
from django.conf import settings

from products.models import ProductVariant
from .utils import is_cake, read_line_key
from discounts.utils import discount_for, get_valid_code


def bag_contents(request):

    bag_items = []
    total = Decimal('0.00')
    product_count = 0
    bag = request.session.get('bag', {})

    for key, quantity in bag.items():
        try:
            variant_id, sliced, message = read_line_key(key)
        except ValueError:
            continue  # skip invalid keys

        variant = ProductVariant.objects.filter(pk=variant_id).first()
        if variant is None:
            continue  # skip if variant does not exist

        unit_price = variant.price
        if message:
            unit_price += settings.MESSAGE_CHARGE
        line_total = unit_price * quantity

        total += line_total
        product_count += quantity
        bag_items.append({
            'line_key': key,
            'variant': variant,
            'product': variant.product,
            'is_cake': is_cake(variant),
            'sliced': sliced,
            'message': message,
            'quantity': quantity,
            'unit_price': unit_price,
            'line_total': line_total,
        })

    discount_code = get_valid_code(
        getattr(request, 'user', None), request.session.get('discount_code'))
    discount = discount_for(total, discount_code)

    context = {
        'bag_items': bag_items,
        'total': total,
        'product_count': product_count,
        'discount_code': discount_code,
        'discount': discount,
        'grand_total': total - discount,
    }

    return context
