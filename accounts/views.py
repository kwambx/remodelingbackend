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


from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Employee, UserRegister, ContactMessage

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
                "is_selected": getattr(e, "is_selected", False),
            }
            for e in employees
        ],
        "users": [
            {
                "id": u.id,
                "username": u.username,
                "email": u.email,
                "is_paid": getattr(u, "is_paid", False),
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
    # Fetch latest 10 messages
    messages = ContactMessage.objects.order_by("-created_at")[:10]
    serializer = ContactMessageSerializer(messages, many=True)
    return Response(serializer.data)







def get_access_token():
    url = "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"
    r = requests.get(url, auth=(settings.SAFARICOM_CONSUMER_KEY, settings.SAFARICOM_CONSUMER_SECRET))
    return r.json()["access_token"]

@api_view(["POST"])
def initiate_payment(request):
    phone = request.data.get("phone")   # e.g. 2547XXXXXXXX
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
        "CallBackURL": "https://versie-unpicaresque-osvaldo.ngrok-free.devapi/payment/callback/",
        "AccountReference": "UserRegistration",
        "TransactionDesc": "Registration payment"
    }

    headers = {"Authorization": f"Bearer {get_access_token()}"}
    res = requests.post("https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest", json=payload, headers=headers)
    return Response(res.json())

@api_view(["POST"])
def payment_callback(request):
    data = request.data
    stk_callback = data.get("Body", {}).get("stkCallback", {})
    result_code = stk_callback.get("ResultCode")

    if result_code == 0:
        # ✅ Payment successful
        # Create the user here or mark them as paid
        return Response({"status": "success"})
    else:
        #
        return Response({"status": "failed", "code": result_code})

from django.http import JsonResponse
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from .models import Payment

class PaymentStatusView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        phone = request.GET.get("phone")

        try:
            payment = Payment.objects.filter(phone=phone).latest("created_at")
            payment_status = {
                "phone": payment.phone,
                "status": payment.status,
                "amount": str(payment.amount),
                "transaction_id": payment.transaction_id,
                "created_at": payment.created_at,
            }
            return JsonResponse(payment_status, status=200)
        except Payment.DoesNotExist:
            return JsonResponse({"error": "No payment found for this phone"}, status=404)


def mpesa_callback(request):
    data = json.loads(request.body)
    phone = data["Body"]["stkCallback"]["CallbackMetadata"]["Item"][4]["Value"]
    amount = data["Body"]["stkCallback"]["CallbackMetadata"]["Item"][0]["Value"]
    transaction_id = data["Body"]["stkCallback"]["CheckoutRequestID"]

    Payment.objects.create(
        phone=phone,
        amount=amount,
        status="Completed",
        transaction_id=transaction_id
    )

    return JsonResponse({"ResultCode": 0, "ResultDesc": "Accepted"})




@api_view(['POST'])
def register_user(request):
    serializer = UserRegisterSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({"message": "User registered successfully"}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def login_user(request):
    email = request.data.get("email")
    password = request.data.get("password")
    try:
        user = UserRegister.objects.get(email=email)
        if check_password(password, user.password):
            return Response({"username": user.username, "email": user.email}, status=status.HTTP_200_OK)
        else:
            return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)
    except UserRegister.DoesNotExist:
        return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)
