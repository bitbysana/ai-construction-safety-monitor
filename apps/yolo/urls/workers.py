from django.urls import path

from ..views import create_worker_api, delete_worker_api, get_workers_api

urlpatterns = [
    path("api/workers/", get_workers_api, name="get_workers_api"),
    path("api/workers/create/", create_worker_api, name="create_worker_api"),
    path("api/workers/<int:worker_id>/delete/", delete_worker_api, name="delete_worker_api"),
]
