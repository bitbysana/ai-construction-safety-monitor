from django.db import models

from .worker import Worker


class DetectionLog(models.Model):
    worker = models.ForeignKey(Worker, on_delete=models.CASCADE)
    time = models.DateTimeField(auto_now_add=True)

    helmet = models.CharField(max_length=20)
    vest = models.CharField(max_length=20)
    glove = models.CharField(max_length=20)

    def __str__(self):
        return f"{self.worker.name} - {self.time}"
