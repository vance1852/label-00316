"""Custom middleware."""
import logging
import traceback
from django.http import JsonResponse

logger = logging.getLogger('apps')


class ExceptionMiddleware:
    """Global exception handling middleware."""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        return self.get_response(request)
    
    def process_exception(self, request, exception):
        """Handle uncaught exceptions."""
        logger.error(f"Uncaught exception: {exception}")
        logger.error(traceback.format_exc())
        
        return JsonResponse({
            'code': 500,
            'message': '服务器内部错误',
            'data': None
        }, status=200)
