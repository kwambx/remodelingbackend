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
from accounts.views import register_user, login_user, initiate_payment,submit_contact,testimonials,employee_register, employee_login, team_page,employee_update,team_page,dashboard, mpesa_callback,list_users,delete_payment,delete_employee,activate_employee,select_employee,unselect_employee,payment_status,pending_users,create_employee,admin_login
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
    path('api/login/', login_user, name='login_user'),
    path('api/initiate-payment/', initiate_payment, name='initiate-payment'), 
    path("api/contact/", submit_contact, name="submit-contact"),
    path("api/testimonials/", testimonials, name="testimonials"),
    path("api/employee/register/", employee_register, name="employee-register"),
    path("api/employee/login/", employee_login, name="employee-login"),
    path("api/employee/update/",employee_update, name="employee_update"), 
    path("api/employee/create/", create_employee, name="create_employee"),
    path("api/team/",team_page, name="team-page"),
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/dashboard/", dashboard, name="dashboard"),
    path("api/payment/callback/", mpesa_callback, name="mpesa-callback"),
    path('api/users/', list_users, name='list_users'),
    path('api/delete_payment/', delete_payment, name='delete_payment'),
    path("api/employees/<int:pk>/delete/", delete_employee, name="delete_employee"),
    path("api/employee/select/<int:employee_id>/", select_employee, name="select-employee"),
    path("api/employee/activate/<int:employee_id>/", activate_employee, name="activate-employee"),
    path("api/employee/unselect/<int:employee_id>/", unselect_employee, name="unselect-employee"),
    path("api/register_user/",register_user, name="register_user"),
    path("api/payment_status/",payment_status,name="payment_status"),
    path("api/pending_users/", pending_users, name="pending_users"),
    path("api/admin/login/",admin_login, name="admin_login"),

 
]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
