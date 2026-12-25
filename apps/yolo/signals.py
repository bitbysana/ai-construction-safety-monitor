from django.dispatch import receiver
from django.db.models.signals import post_delete, post_save

from .models import Worker
from .services.faces import roster


@receiver(post_save, sender=Worker)
def refresh_roster(sender, **kwargs):
    roster.invalidate()


@receiver(post_delete, sender=Worker)
def remove_worker_photo(sender, instance, **kwargs):
    roster.invalidate()

    if instance.image:
        instance.image.delete(save=False)
