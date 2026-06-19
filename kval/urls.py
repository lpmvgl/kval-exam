from django.contrib import admin
from django.urls import include, path

from core.views import ping

urlpatterns = [
    path("admin/", admin.site.urls),
    path("ping/", ping),
    path("", include("core.urls")),
]
