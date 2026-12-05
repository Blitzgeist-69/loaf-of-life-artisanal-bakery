# Helpers for the Loaf of Life bag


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
