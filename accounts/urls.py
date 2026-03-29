from django.urls import path
from accounts.views import register_user, login_user, initiate_payment
from .views import PaymentStatusView

urlpatterns = [
    path('api/register/', register_user),
    path('api/login/', login_user),
    path('api/initiate-payment/', initiate_payment, name='initiate-payment'), 
    path("api/payment_status/", PaymentStatusView.as_view(), name="payment-status"),
]
