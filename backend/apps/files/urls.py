"""File app URL configuration."""
from django.urls import path
from .views import (
    FileUploadView, 
    FileListView, 
    FileDetailView,
    TaskListView,
    TaskDetailView,
    TaskByCodeView,
    TaskFilesView,
    TaskCloseView,
    TaskReopenView
)

urlpatterns = [
    path('files/upload/', FileUploadView.as_view(), name='file-upload'),
    path('files/', FileListView.as_view(), name='file-list'),
    path('files/<int:file_id>/', FileDetailView.as_view(), name='file-detail'),
    
    path('tasks/', TaskListView.as_view(), name='task-list'),
    path('tasks/<int:task_id>/', TaskDetailView.as_view(), name='task-detail'),
    path('tasks/code/<str:task_code>/', TaskByCodeView.as_view(), name='task-by-code'),
    path('tasks/<int:task_id>/files/', TaskFilesView.as_view(), name='task-files'),
    path('tasks/<int:task_id>/close/', TaskCloseView.as_view(), name='task-close'),
    path('tasks/<int:task_id>/reopen/', TaskReopenView.as_view(), name='task-reopen'),
]
