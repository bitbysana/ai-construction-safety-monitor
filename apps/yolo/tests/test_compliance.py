from decimal import Decimal
from datetime import timedelta
from django.test import TestCase
from django.utils import timezone

from .helpers import create_worker
from ..services.ppe import PPEReading
from ..models import DetectionLog, Fine
from ..services.compliance import record_reading
from shared.enums import PPEStatus, ViolationType

EQUIPPED = PPEReading(PPEStatus.YES, PPEStatus.YES, PPEStatus.YES)
NO_HELMET = PPEReading(PPEStatus.NO, PPEStatus.YES, PPEStatus.YES)


class RecordReadingTests(TestCase):

    def setUp(self):
        self.worker = create_worker()

    def test_equipped_worker_is_logged_without_a_fine(self):
        log, fine = record_reading(self.worker, EQUIPPED)

        self.assertEqual(log.helmet, "YES")
        self.assertIsNone(fine)

    def test_single_violation(self):
        log, fine = record_reading(self.worker, NO_HELMET)

        self.assertEqual(fine.detection_log, log)
        self.assertEqual(fine.amount, Decimal("50.00"))
        self.assertEqual(fine.violation_type, ViolationType.NO_HELMET)

    def test_several_violations(self):
        _, fine = record_reading(self.worker, PPEReading())

        self.assertEqual(fine.amount, Decimal("100.00"))
        self.assertEqual(fine.violation_type, ViolationType.MULTIPLE)

    def test_repeated_readings_wait_for_the_interval(self):
        record_reading(self.worker, NO_HELMET)
        self.assertEqual(record_reading(self.worker, NO_HELMET), (None, None))

        earlier = timezone.now() - timedelta(seconds=10)
        DetectionLog.objects.update(time=earlier)
        Fine.objects.update(time=earlier)
        log, fine = record_reading(self.worker, NO_HELMET)

        self.assertIsNotNone(log)
        self.assertIsNone(fine)

        Fine.objects.update(time=timezone.now() - timedelta(seconds=61))
        _, fine = record_reading(self.worker, NO_HELMET)

        self.assertIsNotNone(fine)
