from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

User = get_user_model()


class Command(BaseCommand):
    help = "Seeds a user for development."

    def add_arguments(self, parser):
        parser.add_argument("--username", default="devuser", help="Username for the user")
        parser.add_argument("--email", default="dev@example.com", help="Email for the user")
        parser.add_argument("--password", default="devpass123", help="Password for the user")

    def handle(self, *args, **options):
        username = options["username"]
        email = options["email"]
        password = options["password"]

        user, created = User.objects.update_or_create(
            username=username,
            defaults={"email": email, "is_active": True},
        )
        user.set_password(password)
        user.save()

        if created:
            self.stdout.write(self.style.SUCCESS(f"Created user '{username}'."))
        else:
            self.stdout.write(self.style.SUCCESS(f"Updated user '{username}' with new password."))
