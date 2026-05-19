"""File serializers."""
from rest_framework import serializers
from .models import FileRecord, CollectionTask


class FileRecordSerializer(serializers.ModelSerializer):
    """File record serializer."""

    class Meta:
        model = FileRecord
        fields = [
            'id',
            'original_name',
            'file_size',
            'file_type',
            'task',
            'created_at'
        ]
        read_only_fields = fields


class FileUploadSerializer(serializers.Serializer):
    """File upload request serializer."""

    file = serializers.FileField(
        required=True,
        help_text='上传的文件'
    )
    task_code = serializers.CharField(
        required=False,
        allow_blank=True,
        help_text='收集任务短链接标识'
    )

    def validate_file(self, value):
        if not value.name:
            raise serializers.ValidationError('文件名不能为空')
        return value

    def validate_task_code(self, value):
        if not value:
            return value
        if not CollectionTask.objects.filter(code=value).exists():
            raise serializers.ValidationError('收集任务不存在')
        return value


class CollectionTaskCreateSerializer(serializers.Serializer):
    """Collection task create serializer."""

    title = serializers.CharField(
        max_length=200,
        required=True,
        help_text='任务标题'
    )
    description = serializers.CharField(
        required=False,
        allow_blank=True,
        default='',
        help_text='描述说明'
    )
    deadline = serializers.DateTimeField(
        required=False,
        allow_null=True,
        default=None,
        help_text='截止时间'
    )
    allowed_file_types = serializers.ListField(
        child=serializers.ChoiceField(choices=[
            'image', 'document', 'video', 'audio', 'archive', 'all'
        ]),
        required=False,
        default=['all'],
        help_text='允许的文件类型'
    )
    max_file_size = serializers.ChoiceField(
        choices=[10, 50, 100],
        required=False,
        default=100,
        help_text='单文件大小限制(MB)'
    )
    max_file_count = serializers.IntegerField(
        required=False,
        default=100,
        min_value=1,
        help_text='最大收集文件数'
    )

    def validate_allowed_file_types(self, value):
        if not value:
            return ['all']
        return value


class CollectionTaskSerializer(serializers.ModelSerializer):
    """Collection task detail serializer."""

    collected_count = serializers.IntegerField(read_only=True)
    is_expired = serializers.BooleanField(read_only=True)
    is_full = serializers.BooleanField(read_only=True)
    status_label = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = CollectionTask
        fields = [
            'id',
            'title',
            'description',
            'code',
            'deadline',
            'allowed_file_types',
            'max_file_size',
            'max_file_count',
            'status',
            'status_label',
            'collected_count',
            'is_expired',
            'is_full',
            'created_at'
        ]
        read_only_fields = ['id', 'code', 'created_at']
