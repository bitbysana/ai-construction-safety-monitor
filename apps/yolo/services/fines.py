from decimal import Decimal
from django.utils import timezone
from django.db.models import Count, Q, Sum

from ..models import Fine
from shared.enums import ViolationType
from constants import MULTIPLE_VIOLATION_FINE, SINGLE_VIOLATION_FINE


def serialize_fine(fine):
    return {
        "id": fine.id,
        "worker_name": fine.worker.name,
        "worker_id": fine.worker.worker_id,
        "violation_type": fine.get_violation_type_display(),
        "amount": str(fine.amount),
        "is_paid": fine.is_paid,
        "description": fine.description,
        "timestamp": timezone.localtime(fine.time).strftime("%Y-%m-%d %H:%M:%S"),
    }


def search_fines(search="", status="", violation=""):
    fines = Fine.objects.select_related("worker").order_by("-time", "-id")

    if search:
        fines = fines.filter(
            Q(worker__name__icontains=search) | Q(worker__worker_id__icontains=search)
        )
    if status in ("paid", "unpaid"):
        fines = fines.filter(is_paid=status == "paid")
    if violation in ViolationType.values:
        fines = fines.filter(violation_type=violation)
    return fines


def summarize_fines():
    summary = Fine.objects.aggregate(
        total=Count("id"),
        paid=Count("id", filter=Q(is_paid=True)),
        unpaid=Count("id", filter=Q(is_paid=False)),
        outstanding=Sum("amount", filter=Q(is_paid=False), default=Decimal("0.00")),
        amount=Sum("amount", default=Decimal("0.00")),
    )
    summary["amount"] = f"{summary['amount']:.2f}"
    summary["outstanding"] = f"{summary['outstanding']:.2f}"
    return summary


def issue_fine(worker, missing, detection_log=None):
    if not missing:
        return None

    violations = [f"NO_{item.upper()}" for item in missing]

    if len(violations) > 1:
        amount = MULTIPLE_VIOLATION_FINE
        violation_type = ViolationType.MULTIPLE
        description = f"Multiple violations: {', '.join(violations)}"
    else:
        amount = SINGLE_VIOLATION_FINE
        violation_type = ViolationType(violations[0])
        description = f"Missing {missing[0]}"

    return Fine.objects.create(
        worker=worker,
        amount=amount,
        description=description,
        detection_log=detection_log,
        violation_type=violation_type,
    )


def mark_paid(fine):
    fine.is_paid = True
    fine.save(update_fields=["is_paid"])
    return fine
