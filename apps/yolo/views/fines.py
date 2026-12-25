from django.http import JsonResponse
from django.views.decorators.http import require_POST, require_safe

from ..models import Fine
from constants import FINES_PER_PAGE
from config.utils import json_error, paginate
from ..services import mark_paid, search_fines, serialize_fine, summarize_fines


@require_safe
def all_fines_api(request):
    fines = search_fines(
        search=request.GET.get("search", "").strip(),
        status=request.GET.get("status", ""),
        violation=request.GET.get("violation", ""),
    )
    items, meta = paginate(fines, request.GET.get("page", 1), FINES_PER_PAGE)

    return JsonResponse(
        {
            "fines": [serialize_fine(fine) for fine in items],
            "summary": summarize_fines(),
            **meta,
        }
    )


@require_POST
def mark_fine_paid(request, fine_id):
    fine = Fine.objects.filter(pk=fine_id).first()

    if not fine:
        return json_error("Fine not found", status=404)

    mark_paid(fine)
    return JsonResponse({"success": True, "message": f"Fine #{fine_id} marked as paid"})
