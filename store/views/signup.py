from django.views import View
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST
from django.contrib.auth.hashers import make_password
import re
from django.views import View
from store.models.customer import Customer

class Signup(View):
    def get(self, request):
        return render(request, 'signup.html')

    def post(self, request):
        postData = request.POST
        first_name = postData.get('firstname')
        last_name = postData.get('lastname')
        phone = postData.get('phonenumber')
        address = postData.get('address')
        email = postData.get('email')
        password = postData.get('password')

        # Validation
        error_message = None

        customer = Customer(
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            address=address,
            email=email,
            password=password
        )

        error_message = self.validateCustomer(customer)

        # Saving to DB
        if not error_message:
            print(first_name, last_name, phone, address, email, password)

            customer.password = make_password(customer.password)
            customer.register()
            return redirect('home')  # You can also redirect
        else:
            # Re-render signup page with error
            values = {
                'firstname': first_name,
                'lastname': last_name,
                'phonenumber': phone,
                'address': address,
                'email': email
            }
            return render(request, 'signup.html', {'error': error_message, 'values': values})

    def validateCustomer(self,customer):
        error_message = None;
        if not customer.first_name:
            error_message = "First Name is required."
        elif len(customer.first_name) < 3:
            error_message = "First Name must be at least 3 characters long."
        elif not customer.last_name:
            error_message = "Last Name is required."
        elif len(customer.last_name) < 3:
            error_message = "Last Name must be at least 3 characters long."
        elif not customer.phone:
            error_message = "Phone Number is required."
        elif not customer.phone.isdigit():
            error_message = "Phone Number must contain only digits."
        elif len(customer.phone) < 7 or len(customer.phone) > 15:
            error_message = "Phone Number must be between 7 and 15 digits."
        elif not customer.address:
            error_message = "Address is required."
        elif len(customer.address) < 4:
            error_message = "Address must be at least 4 characters long."
        elif not customer.email:
            error_message = "Email is required."
        elif not re.match(r"[^@]+@[^@]+\.[^@]+", customer.email):
            error_message = "Invalid Email format."
        elif not customer.password:
            error_message = "Password is required."
        elif len(customer.password) < 6:
            error_message = "Password must be at least 6 characters long."
        elif customer.isExists():
            error_message = 'Email Address Already Registered..'

        return error_message
