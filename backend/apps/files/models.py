"""File and collect task models."""
from django.db import models


class CollectTask(models.Model):
    """File collection task model."""
    
    STATUS_ACTIVE = 1
    STATUS_CLOSED = 0
    
    STATUS_CHOICES = (
        (STATUS_ACTIVE, '进行中'),
        (STATUS_CLOSED, '已关闭'),
    )
    
    title = models.CharField(
        max_length=200,
        verbose_name='任务标题'
    )
    description = models.TextField(
        verbose_name='任务描述',
        blank=True,
        default=''
    )
    task_code = models.CharField(
        max_length=16,
        unique=True,
        verbose_name='短链接标识'
    )
    deadline = models.DateTimeField(
        verbose_name='截止时间',
        null=True,
        blank=True,
        default=None
    )
    allowed_file_types = models.CharField(
        max_length=200,
        verbose_name='允许的文件类型',
        default='all'
    )
    max_file_size = models.BigIntegerField(
        verbose_name='单文件大小限制(bytes)',
        default=100 * 1024 * 1024
    )
    max_file_count = models.IntegerField(
        verbose_name='最大收集文件数量',
        default=0
    )
    status = models.SmallIntegerField(
        verbose_name='状态',
        choices=STATUS_CHOICES,
        default=STATUS_ACTIVE
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='创建时间'
    )
    
    class Meta:
        db_table = 'collect_task'
        ordering = ['-created_at']
        verbose_name = '收集任务'
        verbose_name_plural = verbose_name
    
    def __str__(self):
        return self.title


class FileRecord(models.Model):
    """File upload record model."""
    
    task = models.ForeignKey(
        CollectTask,
        on_delete=models.SET_NULL,
        verbose_name='关联任务',
        null=True,
        blank=True,
        related_name='files'
    )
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
