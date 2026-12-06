from django.urls import path

from . import views

urlpatterns = [
    path("tasks", views.TaskListCreateView.as_view(), name="tasks"),
    path("tasks/meta", views.TaskMetaView.as_view(), name="task-meta"),
    path("tasks/awaiting-count", views.AwaitingApprovalCountView.as_view(), name="task-awaiting-count"),
    path("tasks/<int:pk>", views.TaskDetailView.as_view(), name="task-detail"),
    path("tasks/<int:pk>/status", views.TaskStatusView.as_view(), name="task-status"),
    path("tasks/<int:pk>/approve", views.TaskApproveView.as_view(), name="task-approve"),
    path("tasks/<int:pk>/return", views.TaskReturnView.as_view(), name="task-return"),
    path("tasks/<int:pk>/reopen", views.TaskReopenView.as_view(), name="task-reopen"),
    path("tasks/<int:pk>/progress", views.TaskProgressView.as_view(), name="task-progress"),
    path("tasks/<int:pk>/history", views.TaskHistoryView.as_view(), name="task-history"),
    path("tasks/<int:pk>/reports", views.TaskReportsView.as_view(), name="task-reports"),
    path("tasks/<int:pk>/attachments", views.TaskAttachmentsView.as_view(), name="task-attachments"),
    path("attachments/<int:pk>/download", views.AttachmentDownloadView.as_view(), name="attachment-download"),
]
