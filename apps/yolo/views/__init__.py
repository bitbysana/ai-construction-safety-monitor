from .streams import esp32_feed, laptop_feed
from .fines import all_fines_api, mark_fine_paid
from .logs import all_logs_api, detection_log_feed
from .pages import add_worker_page, fines_page, home, logs_page
from .workers import create_worker_api, delete_worker_api, get_workers_api

__all__ = (
    "add_worker_page",
    "all_fines_api",
    "all_logs_api",
    "create_worker_api",
    "delete_worker_api",
    "detection_log_feed",
    "esp32_feed",
    "fines_page",
    "get_workers_api",
    "home",
    "laptop_feed",
    "logs_page",
    "mark_fine_paid",
)
