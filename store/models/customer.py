from django.db import models

class Customer(models.Model):
    first_name = models.CharField(max_length=60)
    last_name = models.CharField(max_length=60)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    email = models.EmailField()
    password = models.CharField()

    def register(self):
        self.save()

    @staticmethod
    def get_customer_by_email(email):
        try:
            return Customer.objects.get(email=email)
        except:
            return False



    def isExists(self):
        if Customer.objects.filter(email = self.email):
            return True

        return False
