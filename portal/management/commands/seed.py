"""Idempotent seed command for demo data.

Run with:  python manage.py seed
"""
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from portal.models import Ticket


USERS = [
    ("demo", "demo12345", "Demo", "User", "demo@kyndryl.example", False),
    ("alice", "alice12345", "Alice", "Nguyen", "alice@kyndryl.example", False),
    ("bob", "bob12345", "Bob", "Martinez", "bob@kyndryl.example", False),
    ("admin", "admin12345", "Admin", "User", "admin@kyndryl.example", True),
]

TICKETS = [
    ("VPN connectivity issue from branch office",
     "Users in the Dallas branch report intermittent VPN drops every ~15 minutes. "
     "Investigating tunnel keepalives and MTU settings on the edge firewall.",
     "open", "high", "alice"),
    ("Payroll export job failing nightly",
     "Scheduled job 'PayrollExport' fails with timeout against the legacy DB. "
     "Suspect long-running blocking query; needs index review.",
     "in_progress", "critical", "bob"),
    ("New laptop request — finance team",
     "Three new hires in finance need standard-issue laptops with the finance image.",
     "open", "low", "demo"),
    ("Outlook search not returning results",
     "User reports Outlook search returns 0 results despite mailbox having items. "
     "Likely indexing service issue.",
     "resolved", "medium", "alice"),
    ("SQL Server CPU spike at 09:00 daily",
     "Production SQL Server hits 95% CPU between 09:00-09:15 every weekday. "
     "Correlates with daily report run.",
     "in_progress", "high", "bob"),
    ("Password reset for finance shared mailbox",
     "Request to reset password and rotate credentials for finance-ops@ shared mailbox.",
     "closed", "low", "demo"),
    ("Application Gateway health probe failures",
     "App Gateway reports backend pool unhealthy intermittently. "
     "Reviewing probe path and timeout configuration.",
     "open", "high", "alice"),
    ("Migrate KC Portal from VM to Azure App Service",
     "Tracking migration of the on-prem portal VM to Azure App Service + Azure SQL + App Gateway. "
     "Current phase: demo & sign-off.",
     "in_progress", "medium", "admin"),
]


class Command(BaseCommand):
    help = "Seed the database with demo users and tickets (idempotent)."

    def handle(self, *args, **options):
        username_to_user: dict[str, User] = {}
        for username, password, first, last, email, is_admin in USERS:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={"first_name": first, "last_name": last, "email": email},
            )
            user.first_name = first
            user.last_name = last
            user.email = email
            user.is_staff = is_admin
            user.is_superuser = is_admin
            user.set_password(password)
            user.save()
            username_to_user[username] = user
            self.stdout.write(self.style.SUCCESS(f"{'created' if created else 'updated'} user: {username}"))

        for title, desc, status, priority, assignee_username in TICKETS:
            assignee = username_to_user.get(assignee_username)
            ticket, created = Ticket.objects.get_or_create(
                title=title,
                defaults={
                    "description": desc,
                    "status": status,
                    "priority": priority,
                    "assignee": assignee,
                },
            )
            if not created:
                ticket.description = desc
                ticket.status = status
                ticket.priority = priority
                ticket.assignee = assignee
                ticket.save()
            self.stdout.write(self.style.SUCCESS(f"{'created' if created else 'updated'} ticket: {title}"))

        self.stdout.write(self.style.SUCCESS("Seed complete."))
