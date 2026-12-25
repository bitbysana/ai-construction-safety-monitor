from .logs import urlpatterns as logs_urls
from .pages import urlpatterns as pages_urls
from .fines import urlpatterns as fines_urls
from .streams import urlpatterns as streams_urls
from .workers import urlpatterns as workers_urls

urlpatterns = pages_urls + streams_urls + logs_urls + fines_urls + workers_urls

__all__ = ("urlpatterns",)
