from django.http import JsonResponse
from django.views.decorators.http import require_safe

from config.utils import paginate
from constants import LOGS_PER_PAGE
from ..services import logs_after, search_logs, serialize_log, summarize_logs


@require_safe
def detection_log_feed(request):
    last_id = request.GET.get("last_id", "")
    logs = logs_after(int(last_id) if last_id.isdecimal() else 0)
    return JsonResponse({"logs": [serialize_log(log, "%H:%M:%S") for log in logs]})


@require_safe
def all_logs_api(request):
    logs = search_logs(
        search=request.GET.get("search", "").strip(),
        status=request.GET.get("status", ""),
    )
    items, meta = paginate(logs, request.GET.get("page", 1), LOGS_PER_PAGE)

    return JsonResponse(
        {
            "logs": [serialize_log(log) for log in items],
            "summary": summarize_logs(),
            **meta,
        }
    )
