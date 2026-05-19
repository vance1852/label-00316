"""Collection task service layer."""
import logging
import random
import string
from datetime import datetime
from django.db import models
from .models import CollectionTask

logger = logging.getLogger('apps')


def generate_task_code(length=8):
    """Generate unique task code."""
    characters = string.ascii_letters + string.digits
    while True:
        code = ''.join(random.choice(characters) for _ in range(length))
        if not CollectionTask.objects.filter(task_code=code).exists():
            return code


class TaskService:
    """Collection task business logic service."""

    @staticmethod
    def create_task(validated_data):
        """Create a new collection task."""
        validated_data['task_code'] = generate_task_code()
        task = CollectionTask.objects.create(**validated_data)
        logger.info(f"Collection task created: {task.title} code={task.task_code}")
        return task

    @staticmethod
    def get_task_list(page=1, page_size=10):
        """Get paginated task list."""
        queryset = CollectionTask.objects.all()
        total = queryset.count()
        start = (page - 1) * page_size
        end = start + page_size
        items = queryset[start:end]
        return items, total

    @staticmethod
    def get_task_by_id(task_id):
        """Get task by ID."""
        return CollectionTask.objects.filter(id=task_id).first()

    @staticmethod
    def get_task_by_code(task_code):
        """Get task by task_code."""
        return CollectionTask.objects.filter(task_code=task_code).first()

    @staticmethod
    def update_task(task_id, validated_data):
        """Update task."""
        task = CollectionTask.objects.filter(id=task_id).first()
        if not task:
            return None
        for key, value in validated_data.items():
            setattr(task, key, value)
        task.save()
        logger.info(f"Collection task updated: id={task_id}")
        return task

    @staticmethod
    def delete_task(task_id):
        """Delete task."""
        task = CollectionTask.objects.filter(id=task_id).first()
        if not task:
            return False
        task.delete()
        logger.info(f"Collection task deleted: id={task_id}")
        return True

    @staticmethod
    def toggle_task_status(task_id, target_status=None):
        """Toggle or set task status."""
        task = CollectionTask.objects.filter(id=task_id).first()
        if not task:
            return None
        if target_status:
            task.status = target_status
        else:
            task.status = CollectionTask.STATUS_CLOSED if task.status == CollectionTask.STATUS_ACTIVE else CollectionTask.STATUS_ACTIVE
        task.save()
        logger.info(f"Task status toggled: id={task_id} status={task.status}")
        return task

    @staticmethod
    def check_file_allowed(task, uploaded_file):
        """
        Check if a file is allowed for this task.

        Returns:
            (allowed: bool, error_msg: str)
        """
        if not task.is_active():
            if task.is_expired():
                return False, '该收集任务已截止'
            if task.file_count() >= task.max_file_count:
                return False, '该收集任务已达到最大文件数'
            return False, '该收集任务已关闭'

        allowed = task.type_list()
        if 'all' not in allowed:
            file_type = uploaded_file.content_type or ''
            file_name = uploaded_file.name.lower()
            matched = False
            for t in allowed:
                if t == 'image' and file_type.startswith('image/'):
                    matched = True
                    break
                if t == 'video' and file_type.startswith('video/'):
                    matched = True
                    break
                if t == 'audio' and file_type.startswith('audio/'):
                    matched = True
                    break
                if t == 'archive' and (
                    'zip' in file_name or 'rar' in file_name or
                    'tar' in file_name or 'gz' in file_name or
                    '7z' in file_name or file_type in (
                        'application/zip', 'application/x-rar-compressed',
                        'application/x-tar', 'application/gzip',
                        'application/x-7z-compressed'
                    )
                ):
                    matched = True
                    break
                if t == 'document' and (
                    file_type.startswith('text/') or
                    file_type.startswith('application/')
                ):
                    doc_exts = ('.pdf', '.doc', '.docx', '.xls', '.xlsx',
                                '.ppt', '.pptx', '.txt', '.csv', '.md',
                                '.rtf', '.odt')
                    if any(file_name.endswith(e) for e in doc_exts):
                        matched = True
                        break
            if not matched:
                type_labels = {
                    'image': '图片',
                    'document': '文档',
                    'video': '视频',
                    'audio': '音频',
                    'archive': '压缩包',
                }
                label_str = '、'.join(type_labels.get(t, t) for t in allowed)
                return False, f'该任务仅支持{label_str}格式'

        if uploaded_file.size > task.max_file_size:
            from utils.response import ApiResponse
            size_mb = round(task.max_file_size / 1024 / 1024, 1)
            return False, f'单文件大小不能超过 {size_mb}MB'

        return True, ''
