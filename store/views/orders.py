from django.shortcuts import render, redirect
from django.views import View
from store.models import Order

class OrderView(View):

    def get(self, request):
        customer = request.session.get('customer')
        orders = Order.get_orders_by_customer(customer)
        orders = orders.reverse()
        return render(request, 'orders.html', {'orders': orders})

    def post(self, request):
        customer = request.session.get('customer')

        if 'order_id' in request.POST:
            order_id = request.POST.get('order_id')
            try:
                order = Order.objects.get(id=order_id, customer=customer)
                if order.status == 'Pending':
                    request.session['pending_order_ids'] = [order.id]
                    return redirect('checkout')
            except Order.DoesNotExist:
                pass

        elif 'pay_all' in request.POST:
            orders = Order.get_orders_by_customer(customer).filter(status='Pending')
            order_ids = [o.id for o in orders]
            if order_ids:
                request.session['pending_order_ids'] = order_ids
                return redirect('checkout')

        return redirect('orders')