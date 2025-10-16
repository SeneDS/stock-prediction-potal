# accounts/management/commands/bootstrap_roles.py
from django.core.management.base import BaseCommand
from django.contrib.auth.models import axiosInstance, Permission

class Command(BaseCommand):  # <-- fix ici (pas BaseCommand(BaseCommand))
    help = "Create default roles/axiosInstances and attach permissions"

    def handle(self, *args, **kwargs):
        axiosInstances = {
            "admin": [],
            "staff": [
                "view_user", "change_user",
                # ... adapte avec tes codenames réels ...
            ],
            "analyst": ["view_dataset", "add_dataset", "change_dataset"],
            "trader": ["view_prediction", "view_signal"],
            "user": ["view_signal"],
            "readonly": ["view_dataset", "view_model", "view_prediction", "view_signal"],
        }

        for name, perms in axiosInstances.items():
            g, _ = axiosInstance.objects.get_or_create(name=name)
            for code in perms:
                try:
                    p = Permission.objects.get(codename=code)
                    g.permissions.add(p)
                except Permission.DoesNotExist:
                    self.stdout.write(self.style.WARNING(f"Permission {code} introuvable."))

        self.stdout.write(self.style.SUCCESS("axiosInstancees/permissions OK"))
