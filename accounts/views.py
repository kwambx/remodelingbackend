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
from django.contrib.auth.hashers import check_password
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Employee, UserRegister, ContactMessage




def sync_user_payment_status(phone):
    try:
        user = UserRegister.objects.get(phone=phone)
        if Payment.objects.filter(phone=phone, status="success").exists():
            if not user.is_paid:
                user.is_paid = True
                user.save()
    except UserRegister.DoesNotExist:
        pass

@api_view(['GET'])
def pending_users(request):
    users = UserRegister.objects.filter(is_paid=False)
    data = [{"username": u.username, "phone": u.phone, "email": u.email} for u in users]
    return Response({"pending_users": data})




from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from .models import Employee, UserRegister, ContactMessage

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from .models import Employee, UserRegister, ContactMessage

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from .models import Employee, UserRegister, ContactMessage

@api_view(["GET"])
@permission_classes([AllowAny])   # allow requests without JWT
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
                "is_selected": e.is_selected,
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










@api_view(['POST'])
def employee_register(request):
    serializer = EmployeeSerializer(data=request.data)
    if serializer.is_valid():
        employee = serializer.save()
        return Response(EmployeeSerializer(employee).data, status=201)
    return Response(serializer.errors, status=400)


@api_view(["POST"])
@permission_classes([AllowAny])
def employee_login(request):
    email = request.data.get("email")
    password = request.data.get("password")

    employee = authenticate(request, username=email, password=password)

    if employee is not None:
        return Response({"message": "Login successful", "redirect": "/form"}, status=status.HTTP_200_OK)
    return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)



@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def create_employee(request):
    serializer = EmployeeSerializer(data=request.data)
    if serializer.is_valid():
        employee = serializer.save()
        return Response(EmployeeSerializer(employee).data, status=201)
    return Response(serializer.errors, status=400)


@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def employee_update (request):
    try:
        employee = Employee.objects.get(email=request.data.get('email'))
    except Employee.DoesNotExist:
        return Response({'error': 'Employee not found'}, status=404)

    serializer = EmployeeSerializer(employee, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=200)
    return Response(serializer.errors, status=400)


from django.contrib.auth.hashers import check_password
from accounts.models import UserRegister

from django.contrib.auth import authenticate

@api_view(["POST"])
@permission_classes([AllowAny])
def admin_login(request):
    email = request.data.get("email")
    password = request.data.get("password")

    user = authenticate(request, username=email, password=password)

    if user is not None and user.is_superuser:
        return Response({"message": "Login successful"}, status=200)

    return Response({"error": "Invalid credentials"}, status=401)






@api_view(['GET'])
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

@api_view(['GET'])
def payment_status(request):
    phone = request.GET.get("phone")
    user = UserRegister.objects.filter(phone=phone).first()
    if user:
        return JsonResponse({"status": "success" if user.is_paid else "pending"})
    return JsonResponse({"error": "User not found"}, status=404)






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

        if phone:
            Payment.objects.create(
                phone=phone,
                amount=amount,
                transaction_id=transaction_id,
                status="Completed" if result_code == 0 else "Failed",
            )

            # ✅ Update user status directly
            if result_code == 0:
                user = UserRegister.objects.filter(phone=phone).first()
                print("Callback phone:", phone)
                print("Found user:", user)
                if user:
                    user.is_paid = True
                    user.save()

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
        serializer.validated_data['password'] = make_password(serializer.validated_data['password'])
        user = serializer.save(is_paid=False)   # ✅ force false at registration

        user_data = {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "phone": user.phone,
            "is_paid": user.is_paid,
        }
        print("User created:", user_data)

        return Response({
            "message": "User registered successfully",
            "user": user_data
        }, status=status.HTTP_201_CREATED)

    else:
        print("Registration failed:", serializer.errors)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)





from django.contrib.auth.hashers import check_password
from rest_framework.response import Response
from rest_framework.decorators import api_view
from accounts.models import UserRegister


@api_view(['POST'])
def login_user(request):
    email = request.data.get('email')
    password = request.data.get('password')

    try:
        user = UserRegister.objects.get(email=email)
    except UserRegister.DoesNotExist:
        return Response({'error': 'Invalid credentials'}, status=401)

    if user.password and check_password(password, user.password):
        return Response({'message': 'Login successful', 'user_id': user.id}, status=200)
    else:
        return Response({'error': 'Invalid credentials'}, status=401)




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
    deleted_count, _ = Payment.objects.filter(phone=phone).delete()

    if deleted_count > 0:
        user = UserRegister.objects.filter(phone=phone).first()
        if user:
            user.is_paid = False
            user.save()
        return Response({"message": f"Deleted {deleted_count} payment(s) for {phone} and reset user status."}, status=200)
    else:
        return Response({"error": "No payment found for this phone"}, status=404)



from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Employee

@api_view(["DELETE"])
@permission_classes([AllowAny])   # allow all requests for now
def delete_employee(request, pk):
    try:
        employee = Employee.objects.get(pk=pk)
        employee.delete()
        return Response({"message": "Employee deleted successfully"})
    except Employee.DoesNotExist:
        return Response({"error": "Employee not found"}, status=404)

@api_view(['POST'])
def select_employee(request):
    user = request.user
    employee_id = request.data.get("employee_id")

    if not user.is_paid:
        return Response({"error": "Payment required before selecting an employee"}, status=403)

    # proceed with selection
    employee = Employee.objects.get(id=employee_id)
    employee.selected_by = user
    employee.save()
    return Response({"message": "Employee selected successfully"})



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
