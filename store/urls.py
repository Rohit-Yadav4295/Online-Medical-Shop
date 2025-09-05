from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from .views import home, login, signup
from .views.login import Login, logout
from .views.signup import Signup
from .views.cart import Cart
from .views.home import Index
from .views.checkout import Checkout
from .views.orders import Order, OrderView
from .middlewares.auth import auth_middleware
from django.urls import path
from store.views.payment import PaymentView
#from .views.checkout import pay_all_orders
from django.urls import path
from store.views.checkout import Checkout
from django.urls import path
from .views.checkout import Checkout, create_checkout_session, payment_success, payment_cancel


urlpatterns = [
    path('', Index.as_view(), name='home'),               # This is your homepage
    path('signup/', signup.Signup.as_view(), name='signup'), # This maps to http://127.0.0.1:8000/signup
    path('login', login.Login.as_view(), name='login' ),
    path('logout', logout, name='logout' ),
    path('cart', Cart.as_view(), name='cart' ),
    path('checkout', Checkout.as_view(), name='checkout' ),

    path('orders', auth_middleware(OrderView.as_view()), name='orders' ),
    path('create-checkout-session/', create_checkout_session, name='create_checkout_session'),
    path('success/', payment_success, name='payment_success'),
    path('cancel/', payment_cancel, name='payment_cancel'),

]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


