"""File service layer."""
import os
import uuid
import logging
from datetime import datetime
from django.conf import settings
from .models import FileRecord, CollectionTask

logger = logging.getLogger('apps')

MIME_TYPE_MAP = {
    'image': ['image/'],
    'document': [
        'application/pdf',
        'application/msword',
        'application/vnd.openxmlformats-officedocument',
        'application/vnd.ms-excel',
        'application/vnd.openxmlformats-officedocument.spreadsheetml',
        'application/vnd.ms-powerpoint',
        'application/vnd.openxmlformats-officedocument.presentationml',
        'text/',
    ],
    'video': ['video/'],
    'audio': ['audio/'],
    'archive': [
        'application/zip',
        'application/x-rar-compressed',
        'application/x-7z-compressed',
        'application/gzip',
        'application/x-tar',
    ],
}


class CollectionTaskService:
    """Collection task business logic service."""

    @staticmethod
    def create_task(validated_data):
        code = CollectionTask.generate_code()
        task = CollectionTask.objects.create(code=code, **validated_data)
        logger.info(f"Collection task created: {task.title} ({code})")
        return task

    @staticmethod
    def get_task_list(page=1, page_size=10):
        queryset = CollectionTask.objects.all()
        total = queryset.count()
        start = (page - 1) * page_size
        end = start + page_size
        items = queryset[start:end]
        return items, total

    @staticmethod
    def get_task_by_id(task_id):
        return CollectionTask.objects.filter(id=task_id).first()

    @staticmethod
    def get_task_by_code(code):
        return CollectionTask.objects.filter(code=code).first()

    @staticmethod
    def toggle_task_status(task_id):
        task = CollectionTask.objects.filter(id=task_id).first()
        if not task:
            return None
        if task.status == 'active':
            task.status = 'closed'
        else:
            task.status = 'active'
        task.save(update_fields=['status'])
        logger.info(f"Task {task.code} status changed to {task.status}")
        return task

    @staticmethod
    def delete_task(task_id):
        task = CollectionTask.objects.filter(id=task_id).first()
        if not task:
            return False
        task.delete()
        logger.info(f"Task {task_id} deleted")
        return True

    @staticmethod
    def get_task_files(task_id, page=1, page_size=10):
        queryset = FileRecord.objects.filter(task_id=task_id)
        total = queryset.count()
        start = (page - 1) * page_size
        end = start + page_size
        items = queryset[start:end]
        return items, total

    @staticmethod
    def validate_file_for_task(task, uploaded_file):
        if task.is_expired:
            raise ValueError('该收集任务已截止，无法上传文件')

        if task.is_full:
            raise ValueError('该收集任务已达到最大文件数，无法继续上传')

        max_size = task.max_file_size * 1024 * 1024
        if uploaded_file.size > max_size:
            raise ValueError(
                f'文件大小超过限制，最大允许 {task.max_file_size}MB'
            )

        allowed_types = task.allowed_file_types
        if allowed_types and 'all' not in allowed_types:
            content_type = (uploaded_file.content_type or '').lower()
            ext = os.path.splitext(uploaded_file.name)[1].lower()

            type_matched = False
            for file_type in allowed_types:
                mime_prefixes = MIME_TYPE_MAP.get(file_type, [])
                for prefix in mime_prefixes:
                    if content_type.startswith(prefix):
                        type_matched = True
                        break
                if file_type == 'document' and ext in [
                    '.pdf', '.doc', '.docx', '.xls', '.xlsx',
                    '.ppt', '.pptx', '.txt', '.csv',
                ]:
                    type_matched = True
                if file_type == 'archive' and ext in [
                    '.zip', '.rar', '.7z', '.gz', '.tar',
                ]:
                    type_matched = True
                if type_matched:
                    break

            if not type_matched:
                type_labels = {
                    'image': '图片', 'document': '文档',
                    'video': '视频', 'audio': '音频',
                    'archive': '压缩包',
                }
                allowed_labels = '/'.join(
                    type_labels.get(t, t) for t in allowed_types
                )
                raise ValueError(
                    f'不支持的文件类型，仅允许上传：{allowed_labels}'
                )


class FileService:
    """File business logic service."""
    
    @staticmethod
    def get_upload_path():
        date_path = datetime.now().strftime('%Y/%m/%d')
        full_path = os.path.join(settings.MEDIA_ROOT, 'uploads', date_path)
        os.makedirs(full_path, exist_ok=True)
        return full_path, date_path
    
    @staticmethod
    def generate_stored_name(original_name):
        ext = os.path.splitext(original_name)[1].lower()
        return f"{uuid.uuid4().hex}{ext}"
    
    @classmethod
    def save_file(cls, uploaded_file, uploader_ip=None, task=None):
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
            task=task
        )
        
        logger.info(
            f"File uploaded: {original_name} -> {stored_name}, "
            f"size={uploaded_file.size}, ip={uploader_ip}, "
            f"task={task.code if task else 'N/A'}"
        )
        
        return record
    
    @staticmethod
    def get_file_list(page=1, page_size=10):
        queryset = FileRecord.objects.filter(task__isnull=True)
        total = queryset.count()
        start = (page - 1) * page_size
        end = start + page_size
        items = queryset[start:end]
        return items, total
    
    @staticmethod
    def get_file_by_id(file_id):
        return FileRecord.objects.filter(id=file_id).first()
    
    @classmethod
    def delete_file(cls, file_id):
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
