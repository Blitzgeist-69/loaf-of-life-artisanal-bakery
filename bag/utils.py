# Helpers for the Loaf of Life bag
from django.conf import settings

from products.models import ProductVariant


def clean_message(text):
    """Remove extra spaces from an iced message. Blank becomes ''."""
    return ' '.join((text or '').split())


def make_line_key(variant_id, sliced, message):
    """Build the bag key for one line, e.g. '4|1|' or '13|0|Happy 40th'."""
    return f'{variant_id}|{int(sliced)}|{message}'


def read_line_key(key):
    """Split a bag key back into variant id, sliced and message."""
    variant_id, sliced, message = key.split('|', 2)
    return int(variant_id), sliced == '1', message


def is_cake(variant):
    """True if this variant belongs to a product in the cakes category."""
    category = variant.product.category
    return category is not None and category.name == 'cakes'


def limit_error(bag, key, new_quantity):
    """
    Return an error message if setting this line to new_quantity
    would break an order limit, otherwise return None.
    """
    contact = (
        'For larger or event orders, please contact us at '
        f'{settings.BAKERY_EMAIL}.'
    )
    proposed = dict(bag)
    proposed[key] = new_quantity

    if new_quantity > settings.MAX_PER_LINE:
        return (
            f'Sorry, you can order up to {settings.MAX_PER_LINE} '
            f'of any one item. {contact}'
        )

    if sum(proposed.values()) > settings.MAX_ITEMS_PER_ORDER:
        return (
            f'Sorry, you can order up to {settings.MAX_ITEMS_PER_ORDER} '
            f'items in one order. {contact}'
        )

    variant_ids = [read_line_key(line_key)[0] for line_key in proposed]
    cake_ids = set(
        ProductVariant.objects.filter(
            id__in=variant_ids, product__category__name='cakes'
        ).values_list('id', flat=True)
    )
    cakes = sum(
        quantity for line_key, quantity in proposed.items()
        if read_line_key(line_key)[0] in cake_ids
    )
    if cakes > settings.MAX_CAKES_PER_ORDER:
        return (
            f'Sorry, you can order up to {settings.MAX_CAKES_PER_ORDER} '
            f'cakes in one order. {contact}'
        )

    return None
