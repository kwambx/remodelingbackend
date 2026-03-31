from django.core.management.base import BaseCommand
from accounts.models import UserRegister, Payment

class Command(BaseCommand):
    help = "Sync Payment records with UserRegister to update is_paid status"

    def handle(self, *args, **kwargs):
        updated_count = 0
        for user in UserRegister.objects.all():
            if user.phone:
                # Check if there's a completed payment for this phone
                if Payment.objects.filter(phone=user.phone, status="Completed").exists():
                    if not user.is_paid:
                        user.is_paid = True
                        user.save()
                        updated_count += 1
                        self.stdout.write(self.style.SUCCESS(
                            f"Updated {user.username} ({user.phone}) to is_paid=True"
                        ))
        self.stdout.write(self.style.SUCCESS(
            f"Sync complete. {updated_count} users updated."
        ))
