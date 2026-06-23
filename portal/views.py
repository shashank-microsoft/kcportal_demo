from django.contrib.auth.decorators import login_required
from django.db import connection
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render

from .models import Ticket


def home(request):
    stats = {
        "total": Ticket.objects.count(),
        "open": Ticket.objects.filter(status="open").count(),
        "in_progress": Ticket.objects.filter(status="in_progress").count(),
        "resolved": Ticket.objects.filter(status="resolved").count(),
    }
    recent = Ticket.objects.select_related("assignee")[:5]
    return render(request, "portal/home.html", {"stats": stats, "recent": recent})


@login_required
def ticket_list(request):
    status = request.GET.get("status", "")
    qs = Ticket.objects.select_related("assignee")
    if status:
        qs = qs.filter(status=status)
    return render(request, "portal/tickets.html", {"tickets": qs, "active_status": status})


@login_required
def ticket_detail(request, pk: int):
    ticket = get_object_or_404(Ticket.objects.select_related("assignee"), pk=pk)
    return render(request, "portal/ticket_detail.html", {"ticket": ticket})


def health(request):
    db_ok = False
    db_vendor = connection.vendor
    try:
        with connection.cursor() as cur:
            cur.execute("SELECT 1")
            cur.fetchone()
        db_ok = True
    except Exception:
        db_ok = False
    return JsonResponse({"status": "ok" if db_ok else "degraded", "db": db_vendor, "db_ok": db_ok})
