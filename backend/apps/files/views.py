"""File API views."""
import logging
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from utils.response import ApiResponse
from .serializers import FileRecordSerializer, FileUploadSerializer
from .services import FileService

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

        Request: multipart/form-data with 'file' field
        Query/Body params: task_code (optional) - collect task short code
        """
        serializer = FileUploadSerializer(data=request.data)
        if not serializer.is_valid():
            errors = serializer.errors
            error_msg = list(errors.values())[0][0] if errors else '参数错误'
            return ApiResponse.error(message=str(error_msg))

        uploaded_file = serializer.validated_data['file']
        client_ip = get_client_ip(request)
        task_code = request.query_params.get('task_code') or request.data.get('task_code') or None

        try:
            record = FileService.save_file(uploaded_file, client_ip, task_code=task_code)
            return ApiResponse.success(
                data=FileRecordSerializer(record).data,
                message='上传成功'
            )
        except PermissionError as e:
            return ApiResponse.error(message=str(e))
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
            task_id: Filter by task ID (optional)
        """
        try:
            page = int(request.query_params.get('page', 1))
            page_size = int(request.query_params.get('page_size', 10))
        except ValueError:
            return ApiResponse.error(message='分页参数格式错误')

        page = max(1, page)
        page_size = min(max(1, page_size), 100)
        task_id = request.query_params.get('task_id')

        items, total = FileService.get_file_list(page, page_size, task_id=task_id)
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
