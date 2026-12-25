from django.db import models


class Worker(models.Model):
    name = models.CharField(max_length=100)
    worker_id = models.CharField(max_length=50, unique=True)
    location = models.CharField(max_length=100)
    image = models.ImageField(upload_to="workers/")

    def __str__(self):
        return self.name
