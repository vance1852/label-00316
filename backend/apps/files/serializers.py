"""File serializers."""
from rest_framework import serializers
from .models import FileRecord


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
    
    def validate_file(self, value):
        """Validate uploaded file."""
        # Max file size: 100MB
        max_size = 100 * 1024 * 1024
        if value.size > max_size:
            raise serializers.ValidationError('文件大小不能超过100MB')
        
        if not value.name:
            raise serializers.ValidationError('文件名不能为空')
        
        return value
