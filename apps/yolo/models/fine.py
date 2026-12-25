from django.db import models

from .worker import Worker
from shared.enums import ViolationType
from .detection_log import DetectionLog


class Fine(models.Model):
    worker = models.ForeignKey(Worker, on_delete=models.CASCADE)
    detection_log = models.ForeignKey(DetectionLog, on_delete=models.CASCADE, null=True, blank=True)
    time = models.DateTimeField(auto_now_add=True)

    violation_type = models.CharField(max_length=20, choices=ViolationType.choices)
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=50.00)
    is_paid = models.BooleanField(default=False)
    description = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ["-time"]

    def __str__(self):
        return f"Fine for {self.worker.name} - {self.violation_type} - ${self.amount}"
