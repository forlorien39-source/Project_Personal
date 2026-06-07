from rest_framework.views import exception_handler
from rest_framework.response import Response


def custom_exception_handler(exc, context):
    """自定义异常处理器"""
    import traceback
    
    response = exception_handler(exc, context)
    
    if response is not None:
        custom_response = {
            'code': response.status_code,
            'message': '请求失败',
            'data': None
        }
        
        if isinstance(response.data, dict):
            if 'detail' in response.data:
                custom_response['message'] = response.data['detail']
            else:
                custom_response['data'] = response.data
        else:
            custom_response['message'] = str(response.data)
        
        return Response(custom_response, status=response.status_code)
    
    # 处理未捕获的异常（500错误）
    import logging
    logger = logging.getLogger(__name__)
    logger.error(f'未处理的异常: {str(exc)}')
    logger.error(traceback.format_exc())
    
    return Response({
        'code': 500,
        'message': f'服务器内部错误: {str(exc)}',
        'data': None
    }, status=500)


def success_response(data=None, message='操作成功', code=200):
    """成功响应"""
    return Response({
        'code': code,
        'message': message,
        'data': data
    })


def error_response(message='操作失败', code=400, data=None):
    """错误响应"""
    return Response({
        'code': code,
        'message': message,
        'data': data
    }, status=code)
