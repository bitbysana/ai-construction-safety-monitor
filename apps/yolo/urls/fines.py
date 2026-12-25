from django.urls import path

from ..views import all_fines_api, mark_fine_paid

urlpatterns = [
    path("api/all-fines/", all_fines_api, name="all_fines_api"),
    path("api/fines/<int:fine_id>/paid/", mark_fine_paid, name="mark_fine_paid"),
]
