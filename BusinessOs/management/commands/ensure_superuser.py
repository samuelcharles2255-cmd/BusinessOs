import os
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    """
    Idempotently create (or ensure permissions on) a Django superuser from
    DJANGO_SUPERUSER_USERNAME, DJANGO_SUPERUSER_EMAIL, and
    DJANGO_SUPERUSER_PASSWORD environment variables.
    """

    help = "Ensure a Django superuser exists based on environment variables."

    def handle(self, *args, **options):
        username = (os.environ.get("DJANGO_SUPERUSER_USERNAME") or "").strip()
        password = os.environ.get("DJANGO_SUPERUSER_PASSWORD") or ""
        email = (os.environ.get("DJANGO_SUPERUSER_EMAIL") or "").strip()

        if not username or not password:
            self.stdout.write(
                "Skipping ensure_superuser: DJANGO_SUPERUSER_USERNAME or "
                "DJANGO_SUPERUSER_PASSWORD is not set."
            )
            return

        if not email:
            email = f"{username}@businessos.local"

        User = get_user_model()
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                "email": email,
                "is_staff": True,
                "is_superuser": True,
                "is_active": True,
            },
        )

        if created:
            user.set_password(password)
            user.save()
            self.stdout.write(
                self.style.SUCCESS(f"Created superuser '{username}' ({email}).")
            )
            return

        updated_fields = []
        if not user.is_staff:
            user.is_staff = True
            updated_fields.append("is_staff")
        if not user.is_superuser:
            user.is_superuser = True
            updated_fields.append("is_superuser")
        if not user.is_active:
            user.is_active = True
            updated_fields.append("is_active")
        if email and not user.email:
            user.email = email
            updated_fields.append("email")

        force_reset = os.environ.get("DJANGO_SUPERUSER_RESET_PASSWORD", "").lower() in (
            "1",
            "true",
            "yes",
        )
        if force_reset:
            user.set_password(password)
            updated_fields.append("password")

        if updated_fields:
            user.save(update_fields=updated_fields)
            self.stdout.write(
                self.style.SUCCESS(
                    f"Updated superuser '{username}' ({', '.join(updated_fields)})."
                )
            )
        else:
            self.stdout.write(f"Superuser '{username}' already exists.")
