from django.db import models
from .product import Product
from .customer import Customer
import datetime

class Order(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    name = models.CharField(max_length=200, default='', null=False, blank=False)
    price = models.IntegerField()
    address = models.CharField(max_length=200, null=True, blank=True)
    phone = models.CharField(max_length=15, blank=True, null=True)  # Added max_length and null/blank
    date = models.DateField(default=datetime.datetime.today)
    status = models.BooleanField(default=False)

    def placeOrder(self):
        # Check for an existing pending (status=False) order for the same product and customer
        existing_order = Order.objects.filter(
            customer=self.customer,
            product=self.product,
            status=False
        ).first()

        if existing_order:
            # Update quantity and price
            existing_order.quantity += self.quantity
            existing_order.price = self.product.price  # Optional: update price if needed
            existing_order.save()
        else:
            self.save()


    @staticmethod
    def get_orders_by_customer(customer_id):
        return Order.objects.filter(customer = customer_id).order_by('-date')