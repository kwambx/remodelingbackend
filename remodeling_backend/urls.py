"""
URL configuration for remodeling_backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path,include
from accounts.views import register_user, login_user, initiate_payment,payment_callback,submit_contact,testimonials,employee_register, employee_login, team_page,employee_update,team_page,dashboard,PaymentStatusView
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)


urlpatterns = [
    path('admin/', admin.site.urls),
     path("", include("accounts.urls")),
    path('api/register/', register_user, name='register'),
    path('api/login/', login_user, name='login'),
    path('api/initiate-payment/', initiate_payment, name='initiate-payment'), 
    path('api/payment/callback/', payment_callback, name='payment-callback'),
    path("api/contact/", submit_contact, name="submit-contact"),
    path("api/testimonials/", testimonials, name="testimonials"),
    path("api/employee/register/", employee_register, name="employee-register"),
    path("api/employee/login/", employee_login, name="employee-login"),
    path("api/employee/update/",employee_update, name="employee_update"), 
    path("api/team/",team_page, name="team-page"),
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/dashboard/", dashboard, name="dashboard"),
    path("api/payment_status/", PaymentStatusView.as_view(), name="payment-status")
]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
