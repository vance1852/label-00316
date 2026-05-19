"""Collection task model."""
from django.db import models


class CollectionTask(models.Model):
    """File collection task model."""

    STATUS_ACTIVE = 'active'
    STATUS_CLOSED = 'closed'
    STATUS_CHOICES = (
        (STATUS_ACTIVE, '进行中'),
        (STATUS_CLOSED, '已关闭'),
    )

    TYPES_IMAGE = 'image'
    TYPES_DOCUMENT = 'document'
    TYPES_VIDEO = 'video'
    TYPES_AUDIO = 'audio'
    TYPES_ARCHIVE = 'archive'
    TYPES_ALL = 'all'

    title = models.CharField(
        max_length=200,
        verbose_name='任务标题'
    )
    description = models.TextField(
        blank=True,
        default='',
        verbose_name='任务描述'
    )
    task_code = models.CharField(
        max_length=8,
        unique=True,
        verbose_name='短链接标识'
    )
    deadline = models.DateTimeField(
        verbose_name='截止时间'
    )
    allowed_types = models.CharField(
        max_length=100,
        verbose_name='允许的文件类型',
        help_text='逗号分隔: image,document,video,audio,archive,all'
    )
    max_file_size = models.BigIntegerField(
        verbose_name='单文件最大字节数'
    )
    max_file_count = models.IntegerField(
        verbose_name='最大收集文件数'
    )
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default=STATUS_ACTIVE,
        verbose_name='任务状态'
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
        return self.title

    def type_list(self):
        return [t.strip() for t in self.allowed_types.split(',') if t.strip()]

    def is_expired(self):
        from django.utils import timezone
        return timezone.now() > self.deadline

    def file_count(self):
        return self.files.count()

    def is_active(self):
        return self.status == self.STATUS_ACTIVE and not self.is_expired() and self.file_count() < self.max_file_count
