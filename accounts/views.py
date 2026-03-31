from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import api_view
from django.contrib.auth.hashers import check_password   # <-- put imports at the top
from .models import UserRegister
from .serializers import UserRegisterSerializer
import requests, base64
from datetime import datetime
from django.conf import settings
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import ContactMessage
from .serializers import ContactMessageSerializer
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from .models import Employee
from .serializers import EmployeeSerializer
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Payment

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Employee, UserRegister, ContactMessage


def sync_user_payment_status(phone):
    try:
        user = UserRegister.objects.get(phone=phone)
        if Payment.objects.filter(phone=phone, status="Completed").exists():
            if not user.is_paid:
                user.is_paid = True
                user.save()
    except UserRegister.DoesNotExist:
        pass




@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dashboard(request):
    employees = Employee.objects.all()
    users = UserRegister.objects.all()
    messages = ContactMessage.objects.all()

    data = {
        "employees_count": employees.count(),
        "users_count": users.count(),
        "employees": [
            {
                "id": e.id,
                "username": e.name or e.email,
                "email": e.email,
                "department": e.department,
                "position": e.position,
                "is_selected": e.is_selected,   # ✅ status visible in dashboard
            }
            for e in employees
        ],
        "users": [
            {
                "id": u.id,
                "username": u.username,
                "email": u.email,
                "is_paid": u.is_paid,
            }
            for u in users
        ],
        "contact_messages": [
            {
                "id": m.id,
                "name": f"{m.first_name} {m.last_name}",
                "message": m.message,
            }
            for m in messages
        ],
    }
    return Response(data)








@api_view(["POST"])
@permission_classes([AllowAny])
def employee_register(request):
    serializer = EmployeeSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({"message": "Employee registered successfully"}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(["POST"])
@permission_classes([AllowAny])
def employee_login(request):
    email = request.data.get("email")
    password = request.data.get("password")

    employee = authenticate(request, username=email, password=password)

    if employee is not None:
        return Response({"message": "Login successful", "redirect": "/form"}, status=status.HTTP_200_OK)
    return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

@api_view(["POST"])
@permission_classes([AllowAny])
def employee_update(request):
    email = request.data.get("email")
    employee = Employee.objects.filter(email=email).first()
    if not employee:
        return Response({"error": "Employee not found"}, status=status.HTTP_404_NOT_FOUND)

    serializer = EmployeeSerializer(employee, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)




@api_view(["GET"])
def team_page(request):
    employees = Employee.objects.all()
    serializer = EmployeeSerializer(employees, many=True)
    return Response(serializer.data)







@api_view(["POST"])
def submit_contact(request):
    serializer = ContactMessageSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({"status": "success", "message": "Message submitted!"}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET"])
def testimonials(request):
    
    messages = ContactMessage.objects.order_by("-created_at")[:10]
    serializer = ContactMessageSerializer(messages, many=True)
    return Response(serializer.data)







def get_access_token():
    url = "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"
    r = requests.get(url, auth=(settings.SAFARICOM_CONSUMER_KEY, settings.SAFARICOM_CONSUMER_SECRET))
    return r.json()["access_token"]

@api_view(["POST"])
def initiate_payment(request):
    phone = request.data.get("phone")   
    amount = 1
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    password = base64.b64encode((settings.SAFARICOM_SHORTCODE + settings.SAFARICOM_PASSKEY + timestamp).encode()).decode()





    payload = {
        "BusinessShortCode": 174379,
        "Password": password,
        "Timestamp": timestamp,
        "TransactionType": "CustomerPayBillOnline",
        "Amount": 1,
        "PartyA": phone,
        "PartyB": 174379,
        "PhoneNumber": phone,
        "CallBackURL": "https://versie-unpicaresque-osvaldo.ngrok-free.dev/api/payment/callback/",
        "AccountReference": "UserRegistration",
        "TransactionDesc": "Registration payment"
    }

    headers = {"Authorization": f"Bearer {get_access_token()}"}
    res = requests.post("https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest", json=payload, headers=headers)
    return Response(res.json())



from django.http import JsonResponse
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from .models import Payment

class PaymentStatusView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        phone = request.GET.get("phone")

        try:
            payment = Payment.objects.filter(phone=phone, status="Completed").latest("created_at")
            payment_status = {
                "phone": payment.phone,
                "status": payment.status,
                "amount": str(payment.amount),
                "transaction_id": payment.transaction_id,
                "created_at": payment.created_at,
            }
            return JsonResponse(payment_status, status=200)
        except Payment.DoesNotExist:
            return JsonResponse({"status": "Pending"}, status=200)





@csrf_exempt
def mpesa_callback(request):
    if request.method == "POST":
        data = json.loads(request.body)
        stk = data.get("Body", {}).get("stkCallback", {})

        result_code = stk.get("ResultCode")
        result_desc = stk.get("ResultDesc")

        metadata = {}
        if "CallbackMetadata" in stk:
            metadata = {
                item["Name"]: item.get("Value")
                for item in stk["CallbackMetadata"]["Item"]
            }

        phone = metadata.get("PhoneNumber")
        amount = metadata.get("Amount")
        transaction_id = metadata.get("MpesaReceiptNumber")

        # Only save if we have a phone number
        if phone:
            Payment.objects.create(
                phone=phone,
                amount=amount,
                transaction_id=transaction_id,
                status="Completed" if result_code == 0 else "Failed",
            )

            if result_code == 0:
                sync_user_payment_status(phone)


        return JsonResponse({"ResultCode": result_code, "ResultDesc": result_desc})

    return JsonResponse({"error": "Invalid request method"}, status=400)







from django.contrib.auth.hashers import make_password

from django.contrib.auth.hashers import make_password
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Payment, UserRegister
from .serializers import UserRegisterSerializer

@api_view(['POST'])
def register_user(request):
    serializer = UserRegisterSerializer(data=request.data)
    if serializer.is_valid():
        # Hash the password before saving
        serializer.validated_data['password'] = make_password(serializer.validated_data['password'])
        user = serializer.save()

        # 🔹 Check if this phone has a completed payment
        phone = serializer.validated_data.get("phone")
        if phone and Payment.objects.filter(phone=phone, status="Completed").exists():
            user.is_paid = True
            user.save()

        # Console log the created user data
        user_data = {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "phone": user.phone,
            "is_paid": user.is_paid,
        }
        print("User created:", user_data)

        # Return the user data so frontend can use it
        return Response({
            "message": "User registered successfully",
            "user": user_data
        }, status=status.HTTP_201_CREATED)

    else:
        print(" Registration failed:", serializer.errors)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)




@api_view(['POST'])
def login_user(request):
    email = request.data.get("email")
    password = request.data.get("password")
    try:
        user = UserRegister.objects.get(email=email)
        if check_password(password, user.password):
            return Response({
                "username": user.username,
                "email": user.email,
                "is_paid": user.is_paid
            }, status=status.HTTP_200_OK)
        else:
            return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)
    except UserRegister.DoesNotExist:
        return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

from django.contrib.auth.hashers import make_password
u = UserRegister.objects.get(email="evans@gmail.com")
u.password = make_password("1234")
u.save()

@api_view(["POST"])
def update_user(request, user_id):
    try:
        user = UserRegister.objects.get(id=user_id)
    except UserRegister.DoesNotExist:
        return Response({"error": "User not found"}, status=404)

    serializer = UserRegisterSerializer(user, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=200)
    return Response(serializer.errors, status=400)



from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import UserRegister
from .serializers import UserRegisterSerializer

@api_view(['GET'])
def list_users(request):
    users = UserRegister.objects.all()
    serializer = UserRegisterSerializer(users, many=True)
    return Response(serializer.data)


from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Payment

@api_view(['DELETE'])
def delete_payment(request):
    phone = request.GET.get("phone")
    try:
        payment = Payment.objects.filter(phone=phone).latest("created_at")
        payment.delete()
        return Response({"message": f"Payment record for {phone} deleted."}, status=200)
    except Payment.DoesNotExist:
        return Response({"error": "No payment found for this phone"}, status=404)


from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Employee

@api_view(["DELETE"])
@permission_classes([IsAuthenticated])  # only allow authenticated admins
def delete_employee(request, employee_id):
    try:
        employee = Employee.objects.get(id=employee_id)
        employee.delete()
        return Response({"message": f"Employee {employee_id} deleted successfully."}, status=200)
    except Employee.DoesNotExist:
        return Response({"error": "Employee not found"}, status=404)

@api_view(["POST"])
def select_employee(request, employee_id):
    try:
        employee = Employee.objects.get(id=employee_id)
        employee.is_selected = True
        employee.save()
        return Response({"message": f"Employee {employee_id} selected."}, status=200)
    except Employee.DoesNotExist:
        return Response({"error": "Employee not found"}, status=404)

@api_view(["POST"])
def unselect_employee(request, employee_id):
    try:
        employee = Employee.objects.get(id=employee_id)
        employee.is_selected = False
        employee.save()
        return Response({"message": f"Employee {employee_id} unselected."}, status=200)
    except Employee.DoesNotExist:
        return Response({"error": "Employee not found"}, status=404)



@api_view(["POST"])
def activate_employee(request, employee_id):
    try:
        employee = Employee.objects.get(id=employee_id)
        employee.is_active = True
        employee.is_selected = False
        employee.save()
        return Response({"message": f"Employee {employee_id} reactivated."}, status=200)
    except Employee.DoesNotExist:
        return Response({"error": "Employee not found"}, status=404)

from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth.hashers import check_password
from accounts.models import UserRegister

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        email = attrs.get("username")  # SimpleJWT still calls it 'username'
        password = attrs.get("password")

        try:
            user = UserRegister.objects.get(email=email)
            if check_password(password, user.password):
                # mimic Django User object
                attrs['username'] = user.email
                return super().validate(attrs)
        except UserRegister.DoesNotExist:
            pass

        raise serializers.ValidationError("Invalid credentials")

class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer
