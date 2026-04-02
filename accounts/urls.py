from django.urls import path
from accounts.views import register_user, initiate_payment


urlpatterns = [
    path('api/register/', register_user),

    path('api/initiate-payment/', initiate_payment, name='initiate-payment'), 
]
