# store/templatetags/cart.py
from django import template

register = template.Library()


@register.filter(name='is_in_cart')
def is_in_cart(product, cart):
    """Check if product is in cart"""
    # Handle case where cart is None, empty, or contains invalid values
    if not cart or not isinstance(cart, dict):
        return False

    try:
        # Convert product id to string for comparison (session keys are strings)
        product_id_str = str(product.id)
        return product_id_str in cart
    except (AttributeError, TypeError, ValueError):
        return False


@register.filter(name='cart_quantity')
def cart_quantity(product, cart):
    """Get quantity of product in cart"""
    # Handle case where cart is None, empty, or contains invalid values
    if not cart or not isinstance(cart, dict):
        return 0

    try:
        # Convert product id to string for lookup
        product_id_str = str(product.id)
        if product_id_str in cart:
            quantity = cart[product_id_str]
            # Ensure quantity is a valid integer
            try:
                return int(quantity)
            except (ValueError, TypeError):
                return 0
        return 0
    except (AttributeError, TypeError, ValueError):
        return 0


@register.filter(name='price_total')
def price_total(product, cart):
    """Calculate total price for a product in cart"""
    try:
        return product.price * cart_quantity(product, cart)
    except (AttributeError, TypeError, ValueError):
        return 0


@register.filter(name='total_cart_price')
def total_cart_price(products, cart):
    """Calculate total price for all products in cart"""
    total = 0
    try:
        for product in products:
            total += price_total(product, cart)
    except (TypeError, ValueError):
        pass
    return total  # This line was incomplete in your original code