import stripe
from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from store.models.orders import Order
from store.models.customer import Customer
from store.models.product import Product
import json

stripe.api_key = settings.STRIPE_SECRET_KEY


class Checkout(View):
    def get(self, request):
        cart = request.session.get('cart', {})
        product_ids = list(cart.keys())
        products = Product.get_products_by_id(product_ids)
        return render(request, 'checkout.html', {
            'products': products,
            'cart': cart,
            'stripe_publishable_key': settings.STRIPE_PUBLISHABLE_KEY
        })

    def post(self, request):
        customer_id = request.session.get('customer')
        if not customer_id:
            return redirect('login')

        customer = Customer.objects.get(id=customer_id)
        cart = request.session.get('cart', {})
        address = request.POST.get('address')
        phone = request.POST.get('phone')
        payment_method = request.POST.get('payment_method')

        request.session['pending_order_ids'] = []

        # Create orders
        product_ids = list(cart.keys())
        products = Product.get_products_by_id(product_ids)
        for product in products:
            quantity = cart[str(product.id)]
            order = Order(
                product=product,
                customer=customer,
                quantity=quantity,
                price=product.price,
                address=address,
                phone=phone
            )
            order.placeOrder()
            request.session['pending_order_ids'].append(order.id)

        # Clear cart after order creation
        request.session['cart'] = {}

        if payment_method == "COD":
            Order.objects.filter(id__in=request.session['pending_order_ids']).update(status=True)
            return redirect('orders')

        elif payment_method == "STRIPE":
            return JsonResponse({'status': 'stripe_redirect'})

        return redirect('checkout')


@csrf_exempt
def create_checkout_session(request):
    pending_ids = request.session.get('pending_order_ids', [])
    if not pending_ids:
        return JsonResponse({'error': 'No pending orders'}, status=400)

    pending_orders = Order.objects.filter(id__in=pending_ids)
    total_amount = sum(order.price * order.quantity for order in pending_orders)

    YOUR_DOMAIN = "http://127.0.0.1:8000"

    checkout_session = stripe.checkout.Session.create(
        payment_method_types=['card'],
        line_items=[
            {
                'price_data': {
                    'currency': 'usd',
                    'unit_amount': int(total_amount * 100 / 133),  # Approx NPR to USD
                    'product_data': {'name': 'Order Payment'},
                },
                'quantity': 1,
            }
        ],
        mode='payment',
        success_url=YOUR_DOMAIN + '/success/',
        cancel_url=YOUR_DOMAIN + '/cancel/',
    )

    return JsonResponse({'id': checkout_session.id})


def payment_success(request):
    pending_ids = request.session.get('pending_order_ids', [])
    if pending_ids:
        Order.objects.filter(id__in=pending_ids).update(status=True)
        request.session['pending_order_ids'] = []

    # Get the most recent order to display info
    customer_id = request.session.get('customer')
    order_id = None
    if customer_id:
        try:
            latest_order = Order.objects.filter(customer_id=customer_id).latest('date')
            order_id = latest_order.id
        except Order.DoesNotExist:
            order_id = None
    else:
        order_id = None

    return render(request, 'success.html', {'order_id': order_id})


def payment_cancel(request):
    return render(request, 'cancel.html')