"""File service layer."""
import os
import uuid
import logging
from datetime import datetime
from django.conf import settings
from .models import FileRecord

logger = logging.getLogger('apps')


class FileService:
    """File business logic service."""

    @staticmethod
    def get_upload_path():
        """Generate upload directory path by date."""
        date_path = datetime.now().strftime('%Y/%m/%d')
        full_path = os.path.join(settings.MEDIA_ROOT, 'uploads', date_path)
        os.makedirs(full_path, exist_ok=True)
        return full_path, date_path

    @staticmethod
    def generate_stored_name(original_name):
        """Generate unique stored filename."""
        ext = os.path.splitext(original_name)[1].lower()
        return f"{uuid.uuid4().hex}{ext}"

    @classmethod
    def save_file(cls, uploaded_file, uploader_ip=None, task_code=None):
        """
        Save uploaded file and create record.

        Args:
            uploaded_file: Django UploadedFile object
            uploader_ip: Client IP address
            task_code: Optional task short code to associate file with

        Returns:
            FileRecord instance
        """
        task = None
        if task_code:
            from apps.tasks.services import TaskService
            task = TaskService.get_task_by_code(task_code)
            if not task:
                raise PermissionError('收集任务不存在')
            allowed, error_msg = TaskService.check_file_allowed(task, uploaded_file)
            if not allowed:
                raise PermissionError(error_msg)

        original_name = uploaded_file.name
        stored_name = cls.generate_stored_name(original_name)
        full_path, relative_path = cls.get_upload_path()

        file_path = os.path.join(full_path, stored_name)
        relative_file_path = os.path.join('uploads', relative_path, stored_name)

        with open(file_path, 'wb+') as destination:
            for chunk in uploaded_file.chunks():
                destination.write(chunk)

        record = FileRecord.objects.create(
            original_name=original_name,
            stored_name=stored_name,
            file_path=relative_file_path,
            file_size=uploaded_file.size,
            file_type=uploaded_file.content_type or '',
            uploader_ip=uploader_ip,
            task=task,
        )

        logger.info(
            f"File uploaded: {original_name} -> {stored_name}, "
            f"size={uploaded_file.size}, ip={uploader_ip}"
            + (f", task={task.task_code}" if task else "")
        )

        return record

    @staticmethod
    def get_file_list(page=1, page_size=10, task_id=None):
        """
        Get paginated file list.

        Args:
            page: Page number (1-based)
            page_size: Items per page
            task_id: Optional task ID to filter by

        Returns:
            tuple: (queryset, total_count)
        """
        queryset = FileRecord.objects.all()
        if task_id:
            queryset = queryset.filter(task_id=task_id)
        total = queryset.count()

        start = (page - 1) * page_size
        end = start + page_size
        items = queryset[start:end]

        return items, total

    @staticmethod
    def get_file_by_id(file_id):
        """Get file record by ID."""
        return FileRecord.objects.filter(id=file_id).first()

    @classmethod
    def delete_file(cls, file_id):
        """
        Delete file and its record.

        Args:
            file_id: File record ID

        Returns:
            bool: Success status
        """
        record = cls.get_file_by_id(file_id)
        if not record:
            return False

        file_path = os.path.join(settings.MEDIA_ROOT, record.file_path)
        if os.path.exists(file_path):
            os.remove(file_path)
            logger.info(f"Physical file deleted: {file_path}")

        original_name = record.original_name
        record.delete()
        logger.info(f"File record deleted: id={file_id}, name={original_name}")

        return True
