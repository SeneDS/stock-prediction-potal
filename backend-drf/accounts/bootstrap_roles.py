# accounts/management/commands/bootstrap_roles.py
from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission

class BaseCommand(BaseCommand):
    help = "Create default roles/groups and attach permissions"

    def handle(self, *args, **kwargs):
        groups = {
            "admin": [],
            "staff": [
                # exemples : à adapter à tes codenames réels
                "view_user", "change_user",
                "view_dataset", "add_dataset", "change_dataset", "delete_dataset",
                "view_model", "add_model", "change_model", "delete_model",
                "view_prediction", "add_prediction", "change_prediction", "delete_prediction",
            ],
            "analyst": [
                "view_dataset", "add_dataset", "change_dataset",
                "view_model", "add_model", "change_model",
                "view_prediction", "add_prediction",
            ],
            "trader": [
                "view_prediction", "view_signal",
                # ex: si tu crées une permission custom pour exécuter des trades
                # "signals.execute_trade",
            ],
            "user": [
                "view_signal",  # lecture basique
            ],
            "readonly": [
                "view_dataset", "view_model", "view_prediction", "view_signal",
            ],
        }

        for name, perms in groups.items():
            g, _ = Group.objects.get_or_create(name=name)
            for code in perms:
                try:
                    p = Permission.objects.get(codename=code)
                    g.permissions.add(p)
                except Permission.DoesNotExist:
                    self.stdout.write(self.style.WARNING(f"Permission {code} introuvable (crée d’abord tes modèles)."))
        self.stdout.write(self.style.SUCCESS("Groupes/permissions OK"))


        #admin = superuser + staff ⇒ tout.
        #staff = accès admin, droits fins via permissions.
        ##readonly = pas d’accès admin, seulement API selon permissions attribuées.