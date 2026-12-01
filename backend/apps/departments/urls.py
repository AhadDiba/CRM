from django.urls import path

from . import views

urlpatterns = [
    path("departments", views.DepartmentListCreateView.as_view(), name="departments"),
    path("departments/<int:pk>", views.DepartmentDetailView.as_view(), name="department-detail"),
    path("departments/<int:pk>/members", views.DepartmentMembersView.as_view(), name="department-members"),
    path("departments/<int:pk>/activity", views.DepartmentActivityView.as_view(), name="department-activity"),
]
