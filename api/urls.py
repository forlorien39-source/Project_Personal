from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    login, get_current_user, statistics,
    UserViewSet, StudyRoomViewSet, SeatViewSet,
    BookingViewSet, ViolationRecordViewSet, SystemConfigViewSet, 
    NotificationViewSet, CleanupRequestViewSet
)

# 创建路由器
router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'study-rooms', StudyRoomViewSet, basename='studyroom')
router.register(r'seats', SeatViewSet, basename='seat')
router.register(r'bookings', BookingViewSet, basename='booking')
router.register(r'violations', ViolationRecordViewSet, basename='violation')
router.register(r'system-config', SystemConfigViewSet, basename='systemconfig')
router.register(r'notifications', NotificationViewSet, basename='notification')
router.register(r'cleanup-requests', CleanupRequestViewSet, basename='cleanuprequest')

urlpatterns = [
    # 认证相关
    path('login/', login, name='login'),
    path('current-user/', get_current_user, name='current-user'),
    
    # 统计接口
    path('statistics/', statistics, name='statistics'),
    
    # 其他路由
    path('', include(router.urls)),
]
