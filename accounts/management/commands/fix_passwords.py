# accounts/management/commands/fix_passwords.py
from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from accounts.models import UserRegister

class Command(BaseCommand):
    help = "Re-hash any plain text passwords in UserRegister"

    def handle(self, *args, **kwargs):
        users = UserRegister.objects.all()
        fixed = 0
        for u in users:
            if not u.password.startswith("pbkdf2_sha256$"):
                u.password = make_password(u.password)
                u.save()
                fixed += 1
        self.stdout.write(self.style.SUCCESS(f"Fixed {fixed} users"))
