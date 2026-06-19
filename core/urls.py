from django.urls import path

from . import views

urlpatterns = [
    path("", views.EntryList.as_view(), name="entry-list"),
    path("new/", views.EntryCreate.as_view(), name="entry-create"),
    path("<int:pk>/change/", views.EntryUpdate.as_view(), name="entry-update"),
    path("<int:pk>/delete/", views.EntryDelete.as_view(), name="entry-delete"),
]
