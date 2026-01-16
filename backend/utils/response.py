"""Unified API response utilities."""
from rest_framework.response import Response
from rest_framework import status


class ApiResponse:
    """Unified API response wrapper."""
    
    @staticmethod
    def success(data=None, message='操作成功', code=200):
        """Return success response."""
        return Response({
            'code': code,
            'message': message,
            'data': data
        }, status=status.HTTP_200_OK)
    
    @staticmethod
    def error(message='操作失败', code=400, data=None):
        """Return error response."""
        return Response({
            'code': code,
            'message': message,
            'data': data
        }, status=status.HTTP_200_OK)
    
    @staticmethod
    def paginated(items, total, page=1, page_size=10):
        """Return paginated response."""
        return Response({
            'code': 200,
            'message': '操作成功',
            'data': {
                'items': items,
                'total': total,
                'page': page,
                'page_size': page_size
            }
        }, status=status.HTTP_200_OK)
