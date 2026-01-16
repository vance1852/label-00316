"""Custom exception handler for DRF."""
import logging
from rest_framework.views import exception_handler
from rest_framework.response import Response

logger = logging.getLogger('apps')


def custom_exception_handler(exc, context):
    """Handle exceptions and return unified response format."""
    response = exception_handler(exc, context)
    
    if response is not None:
        logger.error(f"API Exception: {exc}, Context: {context['view']}")
        return Response({
            'code': response.status_code,
            'message': str(exc.detail) if hasattr(exc, 'detail') else str(exc),
            'data': None
        }, status=200)
    
    # Unhandled exception
    logger.exception(f"Unhandled Exception: {exc}")
    return Response({
        'code': 500,
        'message': '服务器内部错误',
        'data': None
    }, status=200)
