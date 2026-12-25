from django.http import StreamingHttpResponse
from django.views.decorators.http import require_GET
from django.views.decorators.cache import never_cache

from shared.enums import Camera
from config.utils import json_error
from ..services import CameraStream, CameraUnavailable


def stream_response(camera):
    try:
        stream = CameraStream(camera)
    except CameraUnavailable as error:
        return json_error(str(error), status=503)

    return StreamingHttpResponse(stream, content_type="multipart/x-mixed-replace; boundary=frame")


@never_cache
@require_GET
def laptop_feed(request):
    return stream_response(Camera.LAPTOP)


@never_cache
@require_GET
def esp32_feed(request):
    return stream_response(Camera.ESP32)
