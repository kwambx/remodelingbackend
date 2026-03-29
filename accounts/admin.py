
from django.contrib import admin
from .models import Employee, UserRegister, ContactMessage

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ("email", "name", "department", "position", "is_staff", "is_superuser")
    search_fields = ("email", "name", "department", "position")

admin.site.register(UserRegister)
admin.site.register(ContactMessage)
    