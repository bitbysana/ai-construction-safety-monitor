from django.urls import path

from ..views import add_worker_page, fines_page, home, logs_page

urlpatterns = [
    path("", home, name="home"),
    path("logs/", logs_page, name="logs_page"),
    path("fines/", fines_page, name="fines_page"),
    path("add-worker/", add_worker_page, name="add_worker_page"),
]
