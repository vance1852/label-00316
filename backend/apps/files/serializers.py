"""File and collect task serializers."""
from rest_framework import serializers
from django.utils import timezone
from .models import FileRecord, CollectTask
from .services import CollectTaskService


class FileRecordSerializer(serializers.ModelSerializer):
    """File record serializer."""
    
    class Meta:
        model = FileRecord
        fields = [
            'id',
            'original_name',
            'file_size',
            'file_type',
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
        help_text='收集任务标识（可选）'
    )
    
    def validate_file(self, value):
        """Validate uploaded file."""
        max_size = 100 * 1024 * 1024
        if value.size > max_size:
            raise serializers.ValidationError('文件大小不能超过100MB')
        
        if not value.name:
            raise serializers.ValidationError('文件名不能为空')
        
        return value
    
    def validate(self, data):
        """Validate task_code if provided."""
        task_code = data.get('task_code')
        if task_code:
            task = CollectTaskService.get_task_by_code(task_code)
            if not task:
                raise serializers.ValidationError({'task_code': '收集任务不存在'})
            
            is_valid, msg = CollectTaskService.validate_file_for_task(task, data['file'])
            if not is_valid:
                raise serializers.ValidationError({'file': msg})
            
            data['task'] = task
        
        return data


class CollectTaskSerializer(serializers.ModelSerializer):
    """Collect task serializer for list and detail."""
    
    file_count = serializers.SerializerMethodField()
    is_active = serializers.SerializerMethodField()
    allowed_file_types_list = serializers.SerializerMethodField()
    max_file_size_mb = serializers.SerializerMethodField()
    
    class Meta:
        model = CollectTask
        fields = [
            'id',
            'title',
            'description',
            'task_code',
            'deadline',
            'allowed_file_types',
            'allowed_file_types_list',
            'max_file_size',
            'max_file_size_mb',
            'max_file_count',
            'status',
            'is_active',
            'file_count',
            'created_at'
        ]
        read_only_fields = ['id', 'task_code', 'file_count', 'is_active', 'created_at']
    
    def get_file_count(self, obj):
        return CollectTaskService.get_file_count(obj)
    
    def get_is_active(self, obj):
        is_active, _ = CollectTaskService.is_task_active(obj)
        return is_active
    
    def get_allowed_file_types_list(self, obj):
        return obj.allowed_file_types.split(',') if obj.allowed_file_types else []
    
    def get_max_file_size_mb(self, obj):
        return round(obj.max_file_size / (1024 * 1024))


class CollectTaskCreateSerializer(serializers.Serializer):
    """Serializer for creating a collect task."""
    
    FILE_TYPE_CHOICES = ['image', 'document', 'video', 'audio', 'archive', 'all']
    SIZE_OPTIONS = [10 * 1024 * 1024, 50 * 1024 * 1024, 100 * 1024 * 1024]
    
    title = serializers.CharField(
        required=True,
        max_length=200,
        error_messages={'required': '请输入任务标题'}
    )
    description = serializers.CharField(
        required=False,
        default='',
        allow_blank=True
    )
    deadline = serializers.DateTimeField(
        required=False,
        allow_null=True,
        help_text='截止时间，格式：YYYY-MM-DD HH:MM:SS'
    )
    allowed_file_types = serializers.ListField(
        required=False,
        default=['all'],
        child=serializers.CharField()
    )
    max_file_size = serializers.IntegerField(
        required=False,
        default=100 * 1024 * 1024,
        min_value=1 * 1024 * 1024,
        max_value=500 * 1024 * 1024
    )
    max_file_count = serializers.IntegerField(
        required=False,
        default=0,
        min_value=0
    )
    
    def validate_title(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError('任务标题不能为空')
        return value
    
    def validate_allowed_file_types(self, value):
        if not value:
            return ['all']
        
        if 'all' in value:
            return ['all']
        
        for item in value:
            if item not in self.FILE_TYPE_CHOICES:
                raise serializers.ValidationError(f'不支持的文件类型：{item}')
        
        return value
    
    def validate_deadline(self, value):
        if value and value <= timezone.now():
            raise serializers.ValidationError('截止时间必须晚于当前时间')
        return value


class CollectTaskUpdateSerializer(serializers.Serializer):
    """Serializer for updating a collect task."""
    
    FILE_TYPE_CHOICES = ['image', 'document', 'video', 'audio', 'archive', 'all']
    
    title = serializers.CharField(
        required=False,
        max_length=200
    )
    description = serializers.CharField(
        required=False,
        allow_blank=True
    )
    deadline = serializers.DateTimeField(
        required=False,
        allow_null=True
    )
    allowed_file_types = serializers.ListField(
        required=False,
        child=serializers.CharField()
    )
    max_file_size = serializers.IntegerField(
        required=False,
        min_value=1 * 1024 * 1024,
        max_value=500 * 1024 * 1024
    )
    max_file_count = serializers.IntegerField(
        required=False,
        min_value=0
    )
    
    def validate_title(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError('任务标题不能为空')
        return value
    
    def validate_allowed_file_types(self, value):
        if not value:
            return ['all']
        
        if 'all' in value:
            return ['all']
        
        for item in value:
            if item not in self.FILE_TYPE_CHOICES:
                raise serializers.ValidationError(f'不支持的文件类型：{item}')
        
        return value
    
    def validate_deadline(self, value):
        if value and value <= timezone.now():
            raise serializers.ValidationError('截止时间必须晚于当前时间')
        return value
