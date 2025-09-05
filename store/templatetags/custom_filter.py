# store/templatetags/custom_filters.py
from django import template

register = template.Library()

@register.filter(name='is_in_cart')
def is_in_cart(product, cart):
    """Check if product is in cart"""
    if not cart:
        return False

    # Handle the case where cart might contain 'null' values
    try:
        # Convert cart keys to integers safely
        cart_ids = []
        for key in cart.keys():
            try:
                cart_ids.append(int(key))
            except (ValueError, TypeError):
                continue

        return product.id in cart_ids
    except (AttributeError, ValueError):
        return False


@register.filter(name='cart_quantity')
def cart_quantity(product, cart):
    """Get quantity of product in cart"""
    if not cart:
        return 0

    # Handle the case where cart might contain 'null' values
    try:
        # Convert to string for key lookup (since session keys are strings)
        product_id = str(product.id)
        if product_id in cart:
            quantity = cart[product_id]
            # Ensure quantity is a valid integer
            try:
                return int(quantity)
            except (ValueError, TypeError):
                return 0
        return 0
    except (AttributeError, ValueError):
        return 0


@register.filter(name='multiply')
def multiply(value, arg):
    """Multiply the value by the argument"""
    try:
        return float(value) * float(arg)
    except (ValueError, TypeError):
        return 0


@register.filter(name='format_date')
def format_date(value, format_string="M d, Y"):
    """Format date safely handling None values"""
    if not value:
        return "No date"

    try:
        return value.strftime(format_string)
    except (AttributeError, ValueError):
        return "Invalid date"