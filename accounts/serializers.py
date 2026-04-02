from rest_framework import serializers
from django.contrib.auth.hashers import make_password
from .models import UserRegister
from .models import ContactMessage
from .models import Employee
from rest_framework import serializers
from django.contrib.auth.hashers import make_password
from .models import UserRegister

class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = ["id", "email", "department", "position", "password", "name", "bio", "profile_file"]
        extra_kwargs = {"password": {"write_only": True}}

    def create(self, validated_data):
        password = validated_data.pop("password")
        employee = Employee(**validated_data)
        employee.set_password(password)
        employee.save()
        return employee







class ContactMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = ["first_name", "last_name", "message"]




class UserRegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserRegister
        fields = ['id', 'username', 'email', 'phone', 'password', 'is_paid']
        extra_kwargs = {
            'password': {'write_only': True}  # don’t expose password in responses
        }

    def create(self, validated_data):
        validated_data['password'] = make_password(validated_data['password'])
        return super().create(validated_data)

    def update(self, instance, validated_data):
        if 'password' in validated_data:
            validated_data['password'] = make_password(validated_data['password'])
        return super().update(instance, validated_data)