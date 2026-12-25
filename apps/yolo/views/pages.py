from django.conf import settings
from django.shortcuts import render

from shared.enums import ViolationType


def home(request):
    return render(request, "yolo/index.html", {"esp32_configured": bool(settings.ESP32_URL)})


def logs_page(request):
    return render(request, "yolo/logs.html")


def fines_page(request):
    return render(request, "yolo/fines.html", {"violations": ViolationType.choices})


def add_worker_page(request):
    return render(request, "yolo/add_worker.html")
