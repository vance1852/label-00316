"""Task app URL configuration."""
from django.urls import path
from .views import TaskListView, TaskDetailView, TaskToggleView, TaskByCodeView

urlpatterns = [
    path('tasks/', TaskListView.as_view(), name='task-list'),
    path('tasks/<int:task_id>/', TaskDetailView.as_view(), name='task-detail'),
    path('tasks/<int:task_id>/toggle/', TaskToggleView.as_view(), name='task-toggle'),
    path('tasks/code/<str:task_code>/', TaskByCodeView.as_view(), name='task-by-code'),
]
