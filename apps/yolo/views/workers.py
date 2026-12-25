from django.http import JsonResponse
from django.views.decorators.http import (
    require_POST,
    require_safe,
    require_http_methods,
)

from ..models import Worker
from ..forms import WorkerForm
from config.utils import json_error
from ..services.faces import encode_photo


@require_safe
def get_workers_api(request):
    workers = Worker.objects.order_by("name").values("id", "name", "worker_id", "location")
    return JsonResponse({"workers": list(workers)})


@require_POST
def create_worker_api(request):
    form = WorkerForm(request.POST, request.FILES)

    if not form.is_valid():
        return json_error(form.first_error)

    face_found = encode_photo(form.cleaned_data["image"]) is not None
    form.cleaned_data["image"].seek(0)
    worker = form.save()

    return JsonResponse(
        {
            "success": True,
            "message": f"Worker {worker.name} added",
            "face_found": face_found,
            "worker": {"id": worker.id, "name": worker.name, "worker_id": worker.worker_id},
        }
    )


@require_http_methods(["DELETE"])
def delete_worker_api(request, worker_id):
    worker = Worker.objects.filter(pk=worker_id).first()

    if not worker:
        return json_error("Worker not found", status=404)

    worker.delete()
    return JsonResponse({"success": True, "message": "Worker deleted"})
