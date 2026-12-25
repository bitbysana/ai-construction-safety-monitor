import logging
from threading import Lock
from functools import lru_cache
from django.conf import settings

from constants import DETECTION_CONFIDENCE

logger = logging.getLogger(__name__)
model_lock = Lock()


@lru_cache(maxsize=1)
def get_model():
    from ultralytics import YOLO

    logger.info("Loading YOLO weights from %s", settings.YOLO_WEIGHTS.name)
    return YOLO(str(settings.YOLO_WEIGHTS))


def detect(frame):
    with model_lock:
        return get_model()(frame, conf=DETECTION_CONFIDENCE, verbose=False)[0]


def group_boxes(result):
    boxes = {}

    for box in result.boxes:
        label = result.names[int(box.cls[0])]
        boxes.setdefault(label, []).append(tuple(box.xyxy[0].tolist()))
    return boxes
