"""Collection task serializers."""
from rest_framework import serializers
from .models import CollectionTask


class CollectionTaskCreateSerializer(serializers.Serializer):
    """Create collection task serializer."""

    title = serializers.CharField(max_length=200, required=True)
    description = serializers.CharField(required=False, default='', allow_blank=True)
    deadline = serializers.DateTimeField(required=True)
    allowed_types = serializers.CharField(required=True)
    max_file_size = serializers.IntegerField(required=True, min_value=1)
    max_file_count = serializers.IntegerField(required=True, min_value=1)

    def validate_allowed_types(self, value):
        valid_types = {'image', 'document', 'video', 'audio', 'archive', 'all'}
        types = [t.strip() for t in value.split(',') if t.strip()]
        if not types:
            raise serializers.ValidationError('至少选择一种文件类型')
        for t in types:
            if t not in valid_types:
                raise serializers.ValidationError(f'无效的文件类型: {t}')
        if 'all' in types and len(types) > 1:
            raise serializers.ValidationError('选择"全部"时不需要其他类型')
        return ','.join(types)

    def validate_max_file_size(self, value):
        return value


class CollectionTaskUpdateSerializer(serializers.Serializer):
    """Update collection task serializer."""

    title = serializers.CharField(max_length=200, required=False)
    description = serializers.CharField(required=False, allow_blank=True)
    deadline = serializers.DateTimeField(required=False)
    allowed_types = serializers.CharField(required=False)
    max_file_size = serializers.IntegerField(required=False, min_value=1)
    max_file_count = serializers.IntegerField(required=False, min_value=1)
    status = serializers.CharField(required=False)

    def validate_status(self, value):
        if value not in ('active', 'closed'):
            raise serializers.ValidationError('状态只能是 active 或 closed')
        return value

    def validate_allowed_types(self, value):
        if not value:
            return value
        valid_types = {'image', 'document', 'video', 'audio', 'archive', 'all'}
        types = [t.strip() for t in value.split(',') if t.strip()]
        for t in types:
            if t not in valid_types:
                raise serializers.ValidationError(f'无效的文件类型: {t}')
        if 'all' in types and len(types) > 1:
            raise serializers.ValidationError('选择"全部"时不需要其他类型')
        return ','.join(types)


class CollectionTaskSerializer(serializers.ModelSerializer):
    """Collection task detail serializer."""

    file_count = serializers.IntegerField(read_only=True)
    is_expired = serializers.BooleanField(read_only=True)
    is_active = serializers.BooleanField(read_only=True)
    deadline_str = serializers.CharField(read_only=True)

    class Meta:
        model = CollectionTask
        fields = [
            'id',
            'title',
            'description',
            'task_code',
            'deadline',
            'deadline_str',
            'allowed_types',
            'max_file_size',
            'max_file_count',
            'status',
            'created_at',
            'file_count',
            'is_expired',
            'is_active',
        ]
        read_only_fields = ['id', 'task_code', 'created_at', 'file_count', 'is_expired', 'is_active', 'deadline_str']

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['file_count'] = instance.file_count()
        data['is_expired'] = instance.is_expired()
        data['is_active'] = instance.is_active()
        data['deadline_str'] = instance.deadline.strftime('%Y-%m-%d %H:%M:%S')
        return data
