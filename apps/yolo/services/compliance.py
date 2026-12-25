import logging
from threading import Lock
from datetime import timedelta
from django.utils import timezone
from django.db import DatabaseError, transaction

from .fines import issue_fine
from ..models import DetectionLog, Fine
from constants import FINE_INTERVAL_SECONDS, LOG_INTERVAL_SECONDS

logger = logging.getLogger(__name__)
record_lock = Lock()


def is_due(model, worker, seconds):
    since = timezone.now() - timedelta(seconds=seconds)
    return not model.objects.filter(worker=worker, time__gt=since).exists()


def record_reading(worker, reading):
    with record_lock:
        fine_due = not reading.is_compliant and is_due(Fine, worker, FINE_INTERVAL_SECONDS)

        if not fine_due and not is_due(DetectionLog, worker, LOG_INTERVAL_SECONDS):
            return None, None

        try:
            with transaction.atomic():
                log = DetectionLog.objects.create(
                    worker=worker,
                    helmet=reading.helmet,
                    vest=reading.vest,
                    glove=reading.glove,
                )
                fine = issue_fine(worker, reading.missing, log) if fine_due else None
        except DatabaseError:
            logger.exception("Could not record a detection for worker %s", worker.pk)
            return None, None

    if fine:
        logger.info("Fine %s created: %s, $%s", fine.pk, fine.violation_type, fine.amount)
    return log, fine
