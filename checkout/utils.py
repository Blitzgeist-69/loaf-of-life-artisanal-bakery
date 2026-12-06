# Helpers shared by the checkout view and the Stripe webhook

from bag.utils import read_line_key
from products.models import ProductVariant

from .models import OrderLineItem


def create_line_items(order, bag):
    """
    Create one order line for each bag line.
    Prices come from the database, never from the bag.
    """
    for key, quantity in bag.items():
        variant_id, sliced, message = read_line_key(key)
        variant = ProductVariant.objects.get(pk=variant_id)
        OrderLineItem.objects.create(
            order=order,
            variant=variant,
            sliced=sliced,
            iced_message=message,
            quantity=quantity,
        )
