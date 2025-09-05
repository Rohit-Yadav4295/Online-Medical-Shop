from django.views import View
from django.shortcuts import render
from store.models.product import Product

class Cart(View):
    def get(self, request):
        # Ensure cart exists in session
        cart = request.session.get('cart', {})

        # Clean the cart - remove invalid keys
        cleaned_cart = {}
        valid_ids = []

        for key, value in cart.items():
            if str(key).isdigit():
                cleaned_cart[str(key)] = value
                valid_ids.append(int(key))

        # Update session if changes were made
        if cleaned_cart != cart:
            request.session['cart'] = cleaned_cart

        # Fetch products
        products = Product.get_products_by_id(valid_ids) if valid_ids else []

        # Pass both products and cart to template
        return render(request, 'cart.html', {
            'products': products,
            'cart': cleaned_cart  # Important for template filters
        })
