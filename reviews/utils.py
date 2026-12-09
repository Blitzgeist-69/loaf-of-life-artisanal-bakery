from checkout.models import OrderLineItem


def has_bought(user, product):
    """
    True if this user has an order that isn't cancelled
    with any size of this product in it.
    """
    if not user.is_authenticated:
        return False
    return OrderLineItem.objects.filter(
        order__user_profile__user=user,
        variant__product=product,
    ).exclude(order__status='cancelled').exists()
