from django.urls import path

from . import views

urlpatterns = [
    path("announcements", views.AnnouncementListCreateView.as_view(), name="announcements"),
    path("announcements/<int:pk>", views.AnnouncementDetailView.as_view(), name="announcement-detail"),
    path("announcements/<int:pk>/pin", views.AnnouncementPinView.as_view(), name="announcement-pin"),
]
