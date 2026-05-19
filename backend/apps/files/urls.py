"""File app URL configuration."""
from django.urls import path
from .views import (
    FileUploadView, FileListView, FileDetailView,
    CollectionTaskListView, CollectionTaskDetailView,
    CollectionTaskToggleView, CollectionTaskFilesView,
    CollectionTaskByCodeView,
)

urlpatterns = [
    path('files/upload/', FileUploadView.as_view(), name='file-upload'),
    path('files/', FileListView.as_view(), name='file-list'),
    path('files/<int:file_id>/', FileDetailView.as_view(), name='file-detail'),

    path('tasks/', CollectionTaskListView.as_view(), name='task-list'),
    path('tasks/<int:task_id>/', CollectionTaskDetailView.as_view(), name='task-detail'),
    path('tasks/<int:task_id>/toggle/', CollectionTaskToggleView.as_view(), name='task-toggle'),
    path('tasks/<int:task_id>/files/', CollectionTaskFilesView.as_view(), name='task-files'),
    path('tasks/code/<str:code>/', CollectionTaskByCodeView.as_view(), name='task-by-code'),
]
