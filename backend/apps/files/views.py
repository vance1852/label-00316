"""File API views."""
import logging
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from utils.response import ApiResponse
from .serializers import (
    FileRecordSerializer, FileUploadSerializer,
    CollectionTaskCreateSerializer, CollectionTaskSerializer,
)
from .services import FileService, CollectionTaskService

logger = logging.getLogger('apps')


def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


class FileUploadView(APIView):
    parser_classes = [MultiPartParser, FormParser]
    
    def post(self, request):
        serializer = FileUploadSerializer(data=request.data)
        if not serializer.is_valid():
            errors = serializer.errors
            error_msg = list(errors.values())[0][0] if errors else '参数错误'
            return ApiResponse.error(message=str(error_msg))
        
        uploaded_file = serializer.validated_data['file']
        task_code = serializer.validated_data.get('task_code', '')
        client_ip = get_client_ip(request)
        
        task = None
        if task_code:
            task = CollectionTaskService.get_task_by_code(task_code)
            if not task:
                return ApiResponse.error(message='收集任务不存在')
            try:
                CollectionTaskService.validate_file_for_task(task, uploaded_file)
            except ValueError as e:
                return ApiResponse.error(message=str(e))
        else:
            max_size = 100 * 1024 * 1024
            if uploaded_file.size > max_size:
                return ApiResponse.error(message='文件大小不能超过100MB')
        
        try:
            record = FileService.save_file(uploaded_file, client_ip, task=task)
            return ApiResponse.success(
                data=FileRecordSerializer(record).data,
                message='上传成功'
            )
        except Exception as e:
            logger.exception(f"File upload failed: {e}")
            return ApiResponse.error(message='文件上传失败，请重试')


class FileListView(APIView):
    def get(self, request):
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
    def get(self, request, file_id):
        record = FileService.get_file_by_id(file_id)
        if not record:
            return ApiResponse.error(message='文件不存在', code=404)
        return ApiResponse.success(data=FileRecordSerializer(record).data)
    
    def delete(self, request, file_id):
        success = FileService.delete_file(file_id)
        if not success:
            return ApiResponse.error(message='文件不存在', code=404)
        return ApiResponse.success(message='删除成功')


class CollectionTaskListView(APIView):
    def get(self, request):
        try:
            page = int(request.query_params.get('page', 1))
            page_size = int(request.query_params.get('page_size', 10))
        except ValueError:
            return ApiResponse.error(message='分页参数格式错误')
        
        page = max(1, page)
        page_size = min(max(1, page_size), 100)
        
        items, total = CollectionTaskService.get_task_list(page, page_size)
        serializer = CollectionTaskSerializer(items, many=True)
        
        return ApiResponse.paginated(
            items=serializer.data,
            total=total,
            page=page,
            page_size=page_size
        )

    def post(self, request):
        serializer = CollectionTaskCreateSerializer(data=request.data)
        if not serializer.is_valid():
            errors = serializer.errors
            error_msg = list(errors.values())[0][0] if errors else '参数错误'
            return ApiResponse.error(message=str(error_msg))
        
        try:
            task = CollectionTaskService.create_task(serializer.validated_data)
            return ApiResponse.success(
                data=CollectionTaskSerializer(task).data,
                message='创建成功'
            )
        except Exception as e:
            logger.exception(f"Task creation failed: {e}")
            return ApiResponse.error(message='创建收集任务失败，请重试')


class CollectionTaskDetailView(APIView):
    def get(self, request, task_id):
        task = CollectionTaskService.get_task_by_id(task_id)
        if not task:
            return ApiResponse.error(message='收集任务不存在', code=404)
        return ApiResponse.success(data=CollectionTaskSerializer(task).data)

    def delete(self, request, task_id):
        success = CollectionTaskService.delete_task(task_id)
        if not success:
            return ApiResponse.error(message='收集任务不存在', code=404)
        return ApiResponse.success(message='删除成功')


class CollectionTaskToggleView(APIView):
    def post(self, request, task_id):
        task = CollectionTaskService.toggle_task_status(task_id)
        if not task:
            return ApiResponse.error(message='收集任务不存在', code=404)
        return ApiResponse.success(
            data=CollectionTaskSerializer(task).data,
            message='状态更新成功'
        )


class CollectionTaskFilesView(APIView):
    def get(self, request, task_id):
        task = CollectionTaskService.get_task_by_id(task_id)
        if not task:
            return ApiResponse.error(message='收集任务不存在', code=404)
        
        try:
            page = int(request.query_params.get('page', 1))
            page_size = int(request.query_params.get('page_size', 10))
        except ValueError:
            return ApiResponse.error(message='分页参数格式错误')
        
        page = max(1, page)
        page_size = min(max(1, page_size), 100)
        
        items, total = CollectionTaskService.get_task_files(task_id, page, page_size)
        serializer = FileRecordSerializer(items, many=True)
        
        return ApiResponse.paginated(
            items=serializer.data,
            total=total,
            page=page,
            page_size=page_size
        )


class CollectionTaskByCodeView(APIView):
    def get(self, request, code):
        task = CollectionTaskService.get_task_by_code(code)
        if not task:
            return ApiResponse.error(message='收集任务不存在', code=404)
        return ApiResponse.success(data=CollectionTaskSerializer(task).data)
