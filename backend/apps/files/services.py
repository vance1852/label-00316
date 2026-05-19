"""File and collect task service layer."""
import os
import uuid
import random
import string
import logging
from datetime import datetime
from django.conf import settings
from django.utils import timezone
from .models import FileRecord, CollectTask

logger = logging.getLogger('apps')


class CollectTaskService:
    """Collect task business logic service."""
    
    FILE_TYPE_MAP = {
        'image': ['image/'],
        'document': ['application/pdf', 'application/msword', 'application/vnd.openxmlformats',
                     'application/vnd.ms-excel', 'application/vnd.ms-powerpoint', 'text/'],
        'video': ['video/'],
        'audio': ['audio/'],
        'archive': ['application/zip', 'application/x-rar', 'application/x-7z', 'application/x-tar', 'application/gzip'],
    }
    
    @staticmethod
    def generate_task_code(length=8):
        """Generate unique short code for task."""
        chars = string.ascii_letters + string.digits
        while True:
            code = ''.join(random.choices(chars, k=length))
            if not CollectTask.objects.filter(task_code=code).exists():
                return code
    
    @classmethod
    def create_task(cls, data):
        """
        Create a new collect task.
        
        Args:
            data: dict with task fields
            
        Returns:
            CollectTask instance
        """
        task_code = cls.generate_task_code()
        allowed_types = data.get('allowed_file_types', ['all'])
        if isinstance(allowed_types, list):
            allowed_types_str = ','.join(allowed_types)
        else:
            allowed_types_str = allowed_types
        
        task = CollectTask.objects.create(
            title=data['title'],
            description=data.get('description', ''),
            task_code=task_code,
            deadline=data.get('deadline'),
            allowed_file_types=allowed_types_str,
            max_file_size=data.get('max_file_size', 100 * 1024 * 1024),
            max_file_count=data.get('max_file_count', 0),
        )
        
        logger.info(f"Collect task created: id={task.id}, code={task_code}, title={task.title}")
        return task
    
    @staticmethod
    def get_task_list(page=1, page_size=10):
        """
        Get paginated task list.
        
        Returns:
            tuple: (queryset, total_count)
        """
        queryset = CollectTask.objects.all()
        total = queryset.count()
        
        start = (page - 1) * page_size
        end = start + page_size
        items = queryset[start:end]
        
        return items, total
    
    @staticmethod
    def get_task_by_id(task_id):
        """Get task by ID."""
        return CollectTask.objects.filter(id=task_id).first()
    
    @staticmethod
    def get_task_by_code(task_code):
        """Get task by short code."""
        return CollectTask.objects.filter(task_code=task_code).first()
    
    @staticmethod
    def update_task(task, data):
        """Update task fields."""
        if 'title' in data:
            task.title = data['title']
        if 'description' in data:
            task.description = data['description']
        if 'deadline' in data:
            task.deadline = data['deadline']
        if 'allowed_file_types' in data:
            allowed_types = data['allowed_file_types']
            if isinstance(allowed_types, list):
                task.allowed_file_types = ','.join(allowed_types)
            else:
                task.allowed_file_types = allowed_types
        if 'max_file_size' in data:
            task.max_file_size = data['max_file_size']
        if 'max_file_count' in data:
            task.max_file_count = data['max_file_count']
        
        task.save()
        logger.info(f"Collect task updated: id={task.id}")
        return task
    
    @staticmethod
    def close_task(task):
        """Manually close a task."""
        task.status = CollectTask.STATUS_CLOSED
        task.save()
        logger.info(f"Collect task closed: id={task.id}")
        return task
    
    @staticmethod
    def reopen_task(task):
        """Reopen a closed task."""
        task.status = CollectTask.STATUS_ACTIVE
        task.save()
        logger.info(f"Collect task reopened: id={task.id}")
        return task
    
    @staticmethod
    def delete_task(task):
        """Delete a task."""
        task_id = task.id
        title = task.title
        task.delete()
        logger.info(f"Collect task deleted: id={task_id}, title={title}")
        return True
    
    @classmethod
    def is_task_active(cls, task):
        """
        Check if task is active and can accept files.
        
        Checks:
        1. Status is active
        2. Not past deadline
        3. Not reached max file count
        """
        if task.status != CollectTask.STATUS_ACTIVE:
            return False, '任务已关闭'
        
        if task.deadline and timezone.now() > task.deadline:
            return False, '任务已截止'
        
        if task.max_file_count > 0:
            file_count = FileRecord.objects.filter(task=task).count()
            if file_count >= task.max_file_count:
                return False, '已达到最大文件数量'
        
        return True, ''
    
    @classmethod
    def validate_file_for_task(cls, task, uploaded_file):
        """
        Validate if file can be uploaded to this task.
        
        Returns:
            tuple: (is_valid, error_message)
        """
        is_active, msg = cls.is_task_active(task)
        if not is_active:
            return False, msg
        
        if uploaded_file.size > task.max_file_size:
            size_mb = task.max_file_size / (1024 * 1024)
            return False, f'文件大小不能超过 {size_mb:.0f}MB'
        
        allowed_types = task.allowed_file_types.split(',')
        if 'all' not in allowed_types:
            file_type = uploaded_file.content_type or ''
            file_name = uploaded_file.name.lower()
            
            is_allowed = False
            for allowed in allowed_types:
                prefixes = cls.FILE_TYPE_MAP.get(allowed, [])
                for prefix in prefixes:
                    if file_type.startswith(prefix):
                        is_allowed = True
                        break
                    if allowed == 'archive' and (file_name.endswith('.zip') or file_name.endswith('.rar') or 
                                                 file_name.endswith('.7z') or file_name.endswith('.tar') or 
                                                 file_name.endswith('.gz')):
                        is_allowed = True
                        break
                if is_allowed:
                    break
            
            if not is_allowed:
                type_labels = {
                    'image': '图片',
                    'document': '文档',
                    'video': '视频',
                    'audio': '音频',
                    'archive': '压缩包'
                }
                allowed_labels = [type_labels.get(t, t) for t in allowed_types]
                return False, f'仅支持以下文件类型：{", ".join(allowed_labels)}'
        
        return True, ''
    
    @staticmethod
    def get_task_files(task, page=1, page_size=10):
        """
        Get paginated files for a task.
        
        Returns:
            tuple: (queryset, total_count)
        """
        queryset = FileRecord.objects.filter(task=task)
        total = queryset.count()
        
        start = (page - 1) * page_size
        end = start + page_size
        items = queryset[start:end]
        
        return items, total
    
    @staticmethod
    def get_file_count(task):
        """Get file count for a task."""
        return FileRecord.objects.filter(task=task).count()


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
    def save_file(cls, uploaded_file, uploader_ip=None, task=None):
        """
        Save uploaded file and create record.
        
        Args:
            uploaded_file: Django UploadedFile object
            uploader_ip: Client IP address
            task: CollectTask instance (optional)
            
        Returns:
            FileRecord instance
        """
        original_name = uploaded_file.name
        stored_name = cls.generate_stored_name(original_name)
        full_path, relative_path = cls.get_upload_path()
        
        file_path = os.path.join(full_path, stored_name)
        relative_file_path = os.path.join('uploads', relative_path, stored_name)
        
        with open(file_path, 'wb+') as destination:
            for chunk in uploaded_file.chunks():
                destination.write(chunk)
        
        record = FileRecord.objects.create(
            task=task,
            original_name=original_name,
            stored_name=stored_name,
            file_path=relative_file_path,
            file_size=uploaded_file.size,
            file_type=uploaded_file.content_type or '',
            uploader_ip=uploader_ip
        )
        
        task_info = f", task={task.id}" if task else ""
        logger.info(
            f"File uploaded: {original_name} -> {stored_name}, "
            f"size={uploaded_file.size}, ip={uploader_ip}{task_info}"
        )
        
        return record
    
    @staticmethod
    def get_file_list(page=1, page_size=10):
        """
        Get paginated file list.
        
        Args:
            page: Page number (1-based)
            page_size: Items per page
            
        Returns:
            tuple: (queryset, total_count)
        """
        queryset = FileRecord.objects.filter(task__isnull=True)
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
