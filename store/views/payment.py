# payment.py
import json
import requests
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from store.models.orders import Order

class PaymentView(View):
    """
    Checkout view for COD and payment options.
    """
    def get(self, request):
        customer = request.session.get('customer')
        # Get all pending orders for the customer
        orders = Order.objects.filter(customer=customer, status=False)
        total_amount = sum(order.price for order in orders)
        return render(request, 'checkout.html', {'orders': orders, 'total_amount': total_amount})

    def post(self, request):
        # Handle Cash on Delivery
        payment_method = request.POST.get('payment_method')
        customer = request.session.get('customer')

        if payment_method == "COD":
            orders = Order.objects.filter(customer=customer, status=False)
            for order in orders:
                order.status = True  # Confirm order
                order.save()
            return redirect('orders')  # Redirect to orders page

        # Khalti handled via AJAX, just reload checkout
        return redirect('checkout')


@csrf_exempt
def verify_khalti_payment(request):
    """
    AJAX endpoint to verify Khalti payment.
    """
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            token = data.get("token")
            amount = data.get("amount")  # in paisa

            url = "https://khalti.com/api/v2/payment/verify/"
            headers = {"Authorization": "Key test_secret_key_xxxxxxx"}  # Replace with your secret key
            payload = {"token": token, "amount": amount}

            response = requests.post(url, data=payload, headers=headers)
            result = response.json()

            if response.status_code == 200 and result.get("idx"):
                # Payment successful: confirm all pending orders
                customer = request.session.get('customer')
                orders = Order.objects.filter(customer=customer, status=False)
                for order in orders:
                    order.status = True
                    order.save()
                return JsonResponse({"success": True})
            else:
                return JsonResponse({"success": False, "message": result})
        except Exception as e:
            return JsonResponse({"success": False, "message": str(e)})

    return JsonResponse({"success": False, "message": "Invalid request method"})
