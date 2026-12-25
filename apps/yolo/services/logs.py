from django.utils import timezone
from django.db.models import Q, Count

from ..models import DetectionLog
from shared.enums import PPEStatus
from constants import LIVE_FEED_LIMIT

FULLY_EQUIPPED = Q(helmet=PPEStatus.YES, vest=PPEStatus.YES, glove=PPEStatus.YES)


def serialize_log(log, time_format="%Y-%m-%d %H:%M:%S"):
    return {
        "id": log.id,
        "worker_name": log.worker.name,
        "worker_id": log.worker.worker_id,
        "helmet": log.helmet,
        "vest": log.vest,
        "glove": log.glove,
        "timestamp": timezone.localtime(log.time).strftime(time_format),
    }


def search_logs(search="", status=""):
    logs = DetectionLog.objects.select_related("worker").order_by("-time", "-id")

    if search:
        logs = logs.filter(
            Q(worker__name__icontains=search) | Q(worker__worker_id__icontains=search)
        )
    if status == "compliant":
        logs = logs.filter(FULLY_EQUIPPED)
    if status == "violation":
        logs = logs.exclude(FULLY_EQUIPPED)
    return logs


def logs_after(last_id):
    logs = DetectionLog.objects.filter(id__gt=last_id).select_related("worker").order_by("id")
    return logs[:LIVE_FEED_LIMIT]


def summarize_logs():
    summary = DetectionLog.objects.aggregate(
        total=Count("id"),
        compliant=Count("id", filter=FULLY_EQUIPPED),
    )
    return {**summary, "violations": summary["total"] - summary["compliant"]}
