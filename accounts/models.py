from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin

class EmployeeManager(BaseUserManager):
    def create_user(self, email, password=None, department=None, position=None, name=None, bio=None):
        if not email:
            raise ValueError("Employees must have an email address")
        email = self.normalize_email(email)
        user = self.model(
            email=email,
            department=department,
            position=position,
            name=name,
            bio=bio
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None):
        user = self.create_user(email, password)
        user.is_staff = True
        user.is_superuser = True
        user.save(using=self._db)
        return user


class Employee(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=150, blank=True, null=True)
    department = models.CharField(max_length=100, blank=True, null=True)
    position = models.CharField(max_length=100, blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    profile_file = models.FileField(upload_to="profiles/", blank=True, null=True)
    is_selected = models.BooleanField(default=False)   # ✅ track selection
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True) 
    
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []


    objects = EmployeeManager()





class Payment(models.Model):
    phone = models.CharField(max_length=20)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=20,
        choices=[("Pending", "Pending"), ("Completed", "Completed"), ("Failed", "Failed")],
        default="Pending"
    )
    transaction_id = models.CharField(max_length=50, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.phone} - {self.status}"





class UserRegister(models.Model):
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, unique=False, null=True, blank=True)
    password = models.CharField(max_length=128)            # hashed in serializer
    is_paid = models.BooleanField(default=False)           # ✅ track payment status
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.username






class ContactMessage(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField()
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.email}"

