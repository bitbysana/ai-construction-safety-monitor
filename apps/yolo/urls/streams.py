from django.urls import path

from ..views import esp32_feed, laptop_feed

urlpatterns = [
    path("video/esp32/", esp32_feed, name="esp32_feed"),
    path("video/laptop/", laptop_feed, name="laptop_feed"),
]
