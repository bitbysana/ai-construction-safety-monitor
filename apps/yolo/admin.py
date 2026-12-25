from django.contrib import admin

from .models import DetectionLog, Fine, Worker


@admin.register(Worker)
class WorkerAdmin(admin.ModelAdmin):
    list_display = ["name", "worker_id", "location"]
    search_fields = ["name", "worker_id"]


@admin.register(DetectionLog)
class DetectionLogAdmin(admin.ModelAdmin):
    list_display = ["worker", "helmet", "vest", "glove", "time"]
    list_filter = ["helmet", "vest", "glove"]


@admin.register(Fine)
class FineAdmin(admin.ModelAdmin):
    list_display = ["worker", "violation_type", "amount", "is_paid", "time"]
    list_filter = ["is_paid", "violation_type"]
