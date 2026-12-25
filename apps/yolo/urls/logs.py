from django.urls import path

from ..views import all_logs_api, detection_log_feed

urlpatterns = [
    path("api/all-logs/", all_logs_api, name="all_logs_api"),
    path("api/detection-log-feed/", detection_log_feed, name="detection_log_feed"),
]
