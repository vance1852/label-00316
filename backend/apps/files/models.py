"""File record model."""
import string
import random
from django.db import models


class CollectionTask(models.Model):
    """File collection task model."""

    STATUS_CHOICES = [
        ('active', '进行中'),
        ('closed', '已截止'),
    ]

    FILE_TYPE_CHOICES = [
        ('image', '图片'),
        ('document', '文档'),
        ('video', '视频'),
        ('audio', '音频'),
        ('archive', '压缩包'),
        ('all', '全部'),
    ]

    SIZE_LIMIT_CHOICES = [
        (10, '10MB'),
        (50, '50MB'),
        (100, '100MB'),
    ]

    title = models.CharField(
        max_length=200,
        verbose_name='任务标题'
    )
    description = models.TextField(
        blank=True,
        default='',
        verbose_name='描述说明'
    )
    code = models.CharField(
        max_length=8,
        unique=True,
        verbose_name='短链接标识'
    )
    deadline = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='截止时间'
    )
    allowed_file_types = models.JSONField(
        default=list,
        verbose_name='允许的文件类型'
    )
    max_file_size = models.IntegerField(
        default=100,
        verbose_name='单文件大小限制(MB)'
    )
    max_file_count = models.IntegerField(
        default=100,
        verbose_name='最大收集文件数'
    )
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='active',
        verbose_name='状态'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='创建时间'
    )

    class Meta:
        db_table = 'collection_task'
        ordering = ['-created_at']
        verbose_name = '收集任务'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f'{self.title} ({self.code})'

    @staticmethod
    def generate_code():
        chars = string.ascii_letters + string.digits
        while True:
            code = ''.join(random.choices(chars, k=8))
            if not CollectionTask.objects.filter(code=code).exists():
                return code

    @property
    def collected_count(self):
        return self.files.count()

    @property
    def is_expired(self):
        if self.status == 'closed':
            return True
        if self.deadline:
            from django.utils import timezone
            return timezone.now() > self.deadline
        return False

    @property
    def is_full(self):
        return self.collected_count >= self.max_file_count


class FileRecord(models.Model):
    """File upload record model."""
    
    original_name = models.CharField(
        max_length=255,
        verbose_name='原始文件名'
    )
    stored_name = models.CharField(
        max_length=255,
        verbose_name='存储文件名'
    )
    file_path = models.CharField(
        max_length=500,
        verbose_name='文件路径'
    )
    file_size = models.BigIntegerField(
        verbose_name='文件大小(bytes)'
    )
    file_type = models.CharField(
        max_length=100,
        verbose_name='文件MIME类型',
        blank=True,
        default=''
    )
    uploader_ip = models.GenericIPAddressField(
        verbose_name='上传者IP',
        null=True,
        blank=True
    )
    task = models.ForeignKey(
        CollectionTask,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='files',
        verbose_name='所属收集任务'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='上传时间'
    )
    
    class Meta:
        db_table = 'file_record'
        ordering = ['-created_at']
        verbose_name = '文件记录'
        verbose_name_plural = verbose_name
    
    def __str__(self):
        return self.original_name
