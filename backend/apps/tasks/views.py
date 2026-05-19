"""Collection task API views."""
import logging
from django.utils import timezone
from rest_framework.views import APIView
from utils.response import ApiResponse
from .serializers import (
    CollectionTaskCreateSerializer,
    CollectionTaskUpdateSerializer,
    CollectionTaskSerializer,
)
from .services import TaskService

logger = logging.getLogger('apps')


class TaskListView(APIView):
    """Collection task list / create endpoint."""

    def get(self, request):
        """Get paginated task list."""
        try:
            page = int(request.query_params.get('page', 1))
            page_size = int(request.query_params.get('page_size', 12))
        except ValueError:
            return ApiResponse.error(message='分页参数格式错误')

        page = max(1, page)
        page_size = min(max(1, page_size), 100)

        items, total = TaskService.get_task_list(page, page_size)
        serializer = CollectionTaskSerializer(items, many=True)
        return ApiResponse.paginated(
            items=serializer.data,
            total=total,
            page=page,
            page_size=page_size
        )

    def post(self, request):
        """Create a new collection task."""
        serializer = CollectionTaskCreateSerializer(data=request.data)
        if not serializer.is_valid():
            error_msg = list(serializer.errors.values())[0][0] if serializer.errors else '参数错误'
            return ApiResponse.error(message=str(error_msg))

        deadline = serializer.validated_data['deadline']
        if deadline <= timezone.now():
            return ApiResponse.error(message='截止时间必须晚于当前时间')

        task = TaskService.create_task(serializer.validated_data)
        return ApiResponse.success(
            data=CollectionTaskSerializer(task).data,
            message='创建成功'
        )


class TaskDetailView(APIView):
    """Task detail / update / delete endpoint."""

    def get(self, request, task_id):
        """Get task detail."""
        task = TaskService.get_task_by_id(task_id)
        if not task:
            return ApiResponse.error(message='任务不存在', code=404)
        return ApiResponse.success(data=CollectionTaskSerializer(task).data)

    def put(self, request, task_id):
        """Update task."""
        serializer = CollectionTaskUpdateSerializer(data=request.data, partial=True)
        if not serializer.is_valid():
            error_msg = list(serializer.errors.values())[0][0] if serializer.errors else '参数错误'
            return ApiResponse.error(message=str(error_msg))

        if 'deadline' in serializer.validated_data:
            if serializer.validated_data['deadline'] <= timezone.now():
                return ApiResponse.error(message='截止时间必须晚于当前时间')

        task = TaskService.update_task(task_id, serializer.validated_data)
        if not task:
            return ApiResponse.error(message='任务不存在', code=404)
        return ApiResponse.success(
            data=CollectionTaskSerializer(task).data,
            message='更新成功'
        )

    def delete(self, request, task_id):
        """Delete task."""
        success = TaskService.delete_task(task_id)
        if not success:
            return ApiResponse.error(message='任务不存在', code=404)
        return ApiResponse.success(message='删除成功')


class TaskToggleView(APIView):
    """Toggle task status endpoint."""

    def post(self, request, task_id):
        """Toggle task active/closed."""
        task = TaskService.toggle_task_status(task_id)
        if not task:
            return ApiResponse.error(message='任务不存在', code=404)
        status_label = '开启' if task.status == 'active' else '关闭'
        return ApiResponse.success(
            data=CollectionTaskSerializer(task).data,
            message=f'任务已{status_label}'
        )


class TaskByCodeView(APIView):
    """Get task info by task_code (public, for upload page)."""

    def get(self, request, task_code):
        """Get task by short code."""
        task = TaskService.get_task_by_code(task_code)
        if not task:
            return ApiResponse.error(message='任务不存在', code=404)
        return ApiResponse.success(data=CollectionTaskSerializer(task).data)
