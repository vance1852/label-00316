"""File record model."""
from django.db import models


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
        'tasks.CollectionTask',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='files',
        verbose_name='关联收集任务'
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
