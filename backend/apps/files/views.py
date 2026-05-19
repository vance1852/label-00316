"""File and collect task API views."""
import logging
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from utils.response import ApiResponse
from .serializers import (
    FileRecordSerializer, 
    FileUploadSerializer,
    CollectTaskSerializer,
    CollectTaskCreateSerializer,
    CollectTaskUpdateSerializer
)
from .services import FileService, CollectTaskService

logger = logging.getLogger('apps')


def get_client_ip(request):
    """Extract client IP from request."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


class FileUploadView(APIView):
    """File upload endpoint."""
    
    parser_classes = [MultiPartParser, FormParser]
    
    def post(self, request):
        """
        Upload a file.
        
        Request: multipart/form-data with 'file' field and optional 'task_code'
        """
        serializer = FileUploadSerializer(data=request.data)
        if not serializer.is_valid():
            errors = serializer.errors
            error_msg = list(errors.values())[0][0] if errors else '参数错误'
            return ApiResponse.error(message=str(error_msg))
        
        uploaded_file = serializer.validated_data['file']
        task = serializer.validated_data.get('task')
        client_ip = get_client_ip(request)
        
        try:
            record = FileService.save_file(uploaded_file, client_ip, task)
            return ApiResponse.success(
                data=FileRecordSerializer(record).data,
                message='上传成功'
            )
        except Exception as e:
            logger.exception(f"File upload failed: {e}")
            return ApiResponse.error(message='文件上传失败，请重试')


class FileListView(APIView):
    """File list endpoint."""
    
    def get(self, request):
        """
        Get paginated file list.
        
        Query params:
            page: Page number (default: 1)
            page_size: Items per page (default: 10, max: 100)
        """
        try:
            page = int(request.query_params.get('page', 1))
            page_size = int(request.query_params.get('page_size', 10))
        except ValueError:
            return ApiResponse.error(message='分页参数格式错误')
        
        page = max(1, page)
        page_size = min(max(1, page_size), 100)
        
        items, total = FileService.get_file_list(page, page_size)
        serializer = FileRecordSerializer(items, many=True)
        
        return ApiResponse.paginated(
            items=serializer.data,
            total=total,
            page=page,
            page_size=page_size
        )


class FileDetailView(APIView):
    """Single file operations endpoint."""
    
    def get(self, request, file_id):
        """Get file detail by ID."""
        record = FileService.get_file_by_id(file_id)
        if not record:
            return ApiResponse.error(message='文件不存在', code=404)
        
        return ApiResponse.success(data=FileRecordSerializer(record).data)
    
    def delete(self, request, file_id):
        """Delete file by ID."""
        success = FileService.delete_file(file_id)
        if not success:
            return ApiResponse.error(message='文件不存在', code=404)
        
        return ApiResponse.success(message='删除成功')


class TaskListView(APIView):
    """Collect task list endpoint."""
    
    def get(self, request):
        """
        Get paginated task list.
        
        Query params:
            page: Page number (default: 1)
            page_size: Items per page (default: 10, max: 100)
        """
        try:
            page = int(request.query_params.get('page', 1))
            page_size = int(request.query_params.get('page_size', 10))
        except ValueError:
            return ApiResponse.error(message='分页参数格式错误')
        
        page = max(1, page)
        page_size = min(max(1, page_size), 100)
        
        items, total = CollectTaskService.get_task_list(page, page_size)
        serializer = CollectTaskSerializer(items, many=True)
        
        return ApiResponse.paginated(
            items=serializer.data,
            total=total,
            page=page,
            page_size=page_size
        )
    
    def post(self, request):
        """Create a new collect task."""
        serializer = CollectTaskCreateSerializer(data=request.data)
        if not serializer.is_valid():
            errors = serializer.errors
            error_msg = list(errors.values())[0][0] if errors else '参数错误'
            return ApiResponse.error(message=str(error_msg))
        
        try:
            task = CollectTaskService.create_task(serializer.validated_data)
            return ApiResponse.success(
                data=CollectTaskSerializer(task).data,
                message='创建成功'
            )
        except Exception as e:
            logger.exception(f"Create task failed: {e}")
            return ApiResponse.error(message='创建失败，请重试')


class TaskDetailView(APIView):
    """Single collect task operations endpoint."""
    
    def get(self, request, task_id):
        """Get task detail by ID."""
        task = CollectTaskService.get_task_by_id(task_id)
        if not task:
            return ApiResponse.error(message='任务不存在', code=404)
        
        return ApiResponse.success(data=CollectTaskSerializer(task).data)
    
    def put(self, request, task_id):
        """Update task by ID."""
        task = CollectTaskService.get_task_by_id(task_id)
        if not task:
            return ApiResponse.error(message='任务不存在', code=404)
        
        serializer = CollectTaskUpdateSerializer(data=request.data, partial=True)
        if not serializer.is_valid():
            errors = serializer.errors
            error_msg = list(errors.values())[0][0] if errors else '参数错误'
            return ApiResponse.error(message=str(error_msg))
        
        try:
            task = CollectTaskService.update_task(task, serializer.validated_data)
            return ApiResponse.success(
                data=CollectTaskSerializer(task).data,
                message='更新成功'
            )
        except Exception as e:
            logger.exception(f"Update task failed: {e}")
            return ApiResponse.error(message='更新失败，请重试')
    
    def delete(self, request, task_id):
        """Delete task by ID."""
        task = CollectTaskService.get_task_by_id(task_id)
        if not task:
            return ApiResponse.error(message='任务不存在', code=404)
        
        try:
            CollectTaskService.delete_task(task)
            return ApiResponse.success(message='删除成功')
        except Exception as e:
            logger.exception(f"Delete task failed: {e}")
            return ApiResponse.error(message='删除失败，请重试')


class TaskByCodeView(APIView):
    """Get task by short code."""
    
    def get(self, request, task_code):
        """Get task detail by short code."""
        task = CollectTaskService.get_task_by_code(task_code)
        if not task:
            return ApiResponse.error(message='任务不存在', code=404)
        
        return ApiResponse.success(data=CollectTaskSerializer(task).data)


class TaskFilesView(APIView):
    """Get files for a specific task."""
    
    def get(self, request, task_id):
        """
        Get paginated files for a task.
        
        Query params:
            page: Page number (default: 1)
            page_size: Items per page (default: 10, max: 100)
        """
        task = CollectTaskService.get_task_by_id(task_id)
        if not task:
            return ApiResponse.error(message='任务不存在', code=404)
        
        try:
            page = int(request.query_params.get('page', 1))
            page_size = int(request.query_params.get('page_size', 10))
        except ValueError:
            return ApiResponse.error(message='分页参数格式错误')
        
        page = max(1, page)
        page_size = min(max(1, page_size), 100)
        
        items, total = CollectTaskService.get_task_files(task, page, page_size)
        serializer = FileRecordSerializer(items, many=True)
        
        return ApiResponse.paginated(
            items=serializer.data,
            total=total,
            page=page,
            page_size=page_size
        )


class TaskCloseView(APIView):
    """Close a task."""
    
    def post(self, request, task_id):
        """Manually close a task."""
        task = CollectTaskService.get_task_by_id(task_id)
        if not task:
            return ApiResponse.error(message='任务不存在', code=404)
        
        try:
            task = CollectTaskService.close_task(task)
            return ApiResponse.success(
                data=CollectTaskSerializer(task).data,
                message='任务已关闭'
            )
        except Exception as e:
            logger.exception(f"Close task failed: {e}")
            return ApiResponse.error(message='操作失败，请重试')


class TaskReopenView(APIView):
    """Reopen a closed task."""
    
    def post(self, request, task_id):
        """Reopen a closed task."""
        task = CollectTaskService.get_task_by_id(task_id)
        if not task:
            return ApiResponse.error(message='任务不存在', code=404)
        
        try:
            task = CollectTaskService.reopen_task(task)
            return ApiResponse.success(
                data=CollectTaskSerializer(task).data,
                message='任务已重新开启'
            )
        except Exception as e:
            logger.exception(f"Reopen task failed: {e}")
            return ApiResponse.error(message='操作失败，请重试')
