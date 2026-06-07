from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.utils import timezone
from django.db.models import Q, Count
from datetime import datetime, timedelta, date
import hashlib

from .models import User, StudyRoom, Seat, Booking, ViolationRecord, SystemConfig, Notification, CleanupRequest
from .serializers import (
    UserSerializer, UserCreateSerializer, StudyRoomSerializer,
    SeatSerializer, BookingSerializer, BookingCreateSerializer,
    ViolationRecordSerializer, SystemConfigSerializer, NotificationSerializer,
    CleanupRequestSerializer, CleanupRequestCreateSerializer
)
from .utils import success_response, error_response


# 登录接口
@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """用户登录"""
    username = request.data.get('username')
    password = request.data.get('password')
    
    if not username or not password:
        return error_response('用户名和密码不能为空')
    
    try:
        user = User.objects.get(username=username)
    except User.DoesNotExist:
        return error_response('用户不存在')
    
    # MD5 密码验证
    password_md5 = hashlib.md5(password.encode()).hexdigest()
    if user.password != password_md5:
        return error_response('密码错误')
    
    if not user.is_active:
        return error_response('账号已被禁用')
    
    # 检查是否被禁用
    if user.is_banned and user.ban_until:
        if timezone.now() < user.ban_until:
            return error_response(f'账号已被禁用至 {user.ban_until.strftime("%Y-%m-%d %H:%M:%S")}')
        else:
            # 禁用期已过，解除禁用
            user.is_banned = False
            user.ban_until = None
            user.save()
    
    # 生成 JWT Token
    refresh = RefreshToken.for_user(user)
    
    return success_response({
        'token': str(refresh.access_token),
        'refresh': str(refresh),
        'user': UserSerializer(user).data
    }, '登录成功')


# 获取当前用户信息
@api_view(['GET'])
def get_current_user(request):
    """获取当前用户信息"""
    serializer = UserSerializer(request.user)
    return success_response(serializer.data)


# 用户管理
class UserViewSet(viewsets.ModelViewSet):
    """用户管理 ViewSet"""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    
    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer
        return UserSerializer
    
    def create(self, request, *args, **kwargs):
        """创建用户"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return success_response(serializer.data, '用户创建成功')
    
    def list(self, request, *args, **kwargs):
        """获取用户列表"""
        queryset = self.filter_queryset(self.get_queryset())
        
        # 搜索功能
        search = request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(username__icontains=search) | 
                Q(name__icontains=search)
            )
        
        # 角色筛选
        role = request.query_params.get('role', None)
        if role:
            queryset = queryset.filter(role=role)
        
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return success_response(serializer.data)
    
    def update(self, request, *args, **kwargs):
        """更新用户信息"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return success_response(serializer.data, '用户信息更新成功')
    
    def destroy(self, request, *args, **kwargs):
        """删除用户"""
        instance = self.get_object()
        self.perform_destroy(instance)
        return success_response(message='用户删除成功')


# 自习室管理
class StudyRoomViewSet(viewsets.ModelViewSet):
    """自习室管理 ViewSet"""
    queryset = StudyRoom.objects.all()
    serializer_class = StudyRoomSerializer
    
    def create(self, request, *args, **kwargs):
        """
        创建自习室
        支持创建时自动生成指定数量的座位
        请求参数：
        - name: 自习室名称
        - building: 楼栋
        - floor: 楼层
        - description: 描述
        - seat_count: 座位数量（可选，默认0）
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # 创建自习室
        study_room = serializer.save()
        
        # 获取座位数量
        seat_count = request.data.get('seat_count', 0)
        
        if seat_count and int(seat_count) > 0:
            # 自动创建座位
            seat_count = int(seat_count)
            created_seats = []
            
            for i in range(1, seat_count + 1):
                seat = Seat.objects.create(
                    study_room=study_room,
                    seat_number=f'{i:03d}',  # 格式化为001, 002, 003...
                    has_power=True,
                    has_lamp=False,
                    is_active=True
                )
                created_seats.append(seat)
            
            # 更新自习室的座位统计
            study_room.total_seats = seat_count
            study_room.available_seats = seat_count
            study_room.save()
        
        return success_response(
            serializer.data,
            f'自习室创建成功，已自动创建{seat_count}个座位' if seat_count > 0 else '自习室创建成功'
        )
    
    def list(self, request, *args, **kwargs):
        """获取自习室列表"""
        queryset = self.filter_queryset(self.get_queryset())
        
        # 楼栋筛选
        building = request.query_params.get('building', None)
        if building:
            queryset = queryset.filter(building=building)
        
        # 楼层筛选
        floor = request.query_params.get('floor', None)
        if floor:
            queryset = queryset.filter(floor=floor)
        
        serializer = self.get_serializer(queryset, many=True)
        return success_response(serializer.data)
    
    def update(self, request, *args, **kwargs):
        """更新自习室"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return success_response(serializer.data, '自习室更新成功')
    
    def destroy(self, request, *args, **kwargs):
        """删除自习室"""
        instance = self.get_object()
        self.perform_destroy(instance)
        return success_response(message='自习室删除成功')
    
    @action(detail=False, methods=['get'])
    def buildings(self, request):
        """获取所有楼栋"""
        buildings = StudyRoom.objects.values_list('building', flat=True).distinct()
        return success_response(list(buildings))
    
    @action(detail=False, methods=['get'])
    def floors(self, request):
        """获取指定楼栋的所有楼层"""
        building = request.query_params.get('building', None)
        if not building:
            return error_response('请指定楼栋')
        
        floors = StudyRoom.objects.filter(building=building).values_list('floor', flat=True).distinct()
        return success_response(sorted(list(floors)))
    
    @action(detail=True, methods=['post'])
    def toggle_status(self, request, pk=None):
        """切换自习室的启用/禁用状态"""
        study_room = self.get_object()
        study_room.is_active = not study_room.is_active
        study_room.save()
        
        status_text = '启用' if study_room.is_active else '禁用'
        return success_response(
            {'is_active': study_room.is_active},
            f'自习室已{status_text}'
        )


# 座位管理
class SeatViewSet(viewsets.ModelViewSet):
    """座位管理 ViewSet"""
    queryset = Seat.objects.select_related('study_room').all()
    serializer_class = SeatSerializer
    
    def create(self, request, *args, **kwargs):
        """创建座位"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        
        # 更新自习室座位统计
        study_room = serializer.instance.study_room
        study_room.total_seats = study_room.seats.filter(is_active=True).count()
        study_room.available_seats = study_room.seats.filter(is_active=True, status='available').count()
        study_room.save()
        
        return success_response(serializer.data, '座位创建成功')
    
    def list(self, request, *args, **kwargs):
        """获取座位列表"""
        queryset = self.filter_queryset(self.get_queryset())
        
        # 自习室筛选
        study_room = request.query_params.get('study_room', None)
        if study_room:
            queryset = queryset.filter(study_room_id=study_room)
        
        # 楼栋筛选
        building = request.query_params.get('building', None)
        if building:
            queryset = queryset.filter(study_room__building=building)
        
        # 楼层筛选
        floor = request.query_params.get('floor', None)
        if floor:
            queryset = queryset.filter(study_room__floor=floor)
        
        # 状态筛选
        seat_status = request.query_params.get('status', None)
        if seat_status:
            queryset = queryset.filter(status=seat_status)
        
        serializer = self.get_serializer(queryset, many=True)
        return success_response(serializer.data)
    
    def update(self, request, *args, **kwargs):
        """更新座位"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        old_room = instance.study_room
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        # 更新相关自习室的座位统计
        for room in set([old_room, serializer.instance.study_room]):
            room.total_seats = room.seats.filter(is_active=True).count()
            room.available_seats = room.seats.filter(is_active=True, status='available').count()
            room.save()
        
        return success_response(serializer.data, '座位更新成功')
    
    def destroy(self, request, *args, **kwargs):
        """删除座位"""
        instance = self.get_object()
        study_room = instance.study_room
        self.perform_destroy(instance)
        
        # 更新自习室座位统计
        study_room.total_seats = study_room.seats.filter(is_active=True).count()
        study_room.available_seats = study_room.seats.filter(is_active=True, status='available').count()
        study_room.save()
        
        return success_response(message='座位删除成功')
    
    @action(detail=True, methods=['get'])
    def available_times(self, request, pk=None):
        """获取座位的可用时间段"""
        seat = self.get_object()
        booking_date = request.query_params.get('date', str(date.today()))
        
        # 获取该座位当天的预约记录
        bookings = Booking.objects.filter(
            seat=seat,
            booking_date=booking_date,
            status__in=['pending', 'confirmed']
        ).order_by('start_time')
        
        occupied_times = []
        for booking in bookings:
            occupied_times.append({
                'start_time': str(booking.start_time),
                'end_time': str(booking.end_time)
            })
        
        return success_response({
            'seat': SeatSerializer(seat).data,
            'occupied_times': occupied_times
        })
    
    @action(detail=True, methods=['post'])
    def toggle_status(self, request, pk=None):
        """切换座位的启用/禁用状态"""
        seat = self.get_object()
        seat.is_active = not seat.is_active
        seat.save()
        
        # 更新自习室座位统计
        study_room = seat.study_room
        study_room.total_seats = study_room.seats.filter(is_active=True).count()
        study_room.available_seats = study_room.seats.filter(is_active=True, status='available').count()
        study_room.save()
        
        status_text = '启用' if seat.is_active else '禁用'
        return success_response(
            {'is_active': seat.is_active},
            f'座位已{status_text}'
        )
    
    @action(detail=True, methods=['get'])
    def get_booking_url(self, request, pk=None):
        """获取座位预约URL（用于生成二维码）"""
        from django.conf import settings
        seat = self.get_object()
        
        # 优先使用配置文件中的前端URL
        frontend_base_url = getattr(settings, 'FRONTEND_BASE_URL', None)
        
        # 如果配置文件中没有，则从请求头获取
        if not frontend_base_url:
            frontend_base_url = request.META.get('HTTP_ORIGIN', 'http://localhost:8080')
            
            # 如果是从API请求，可能需要从Referer获取
            if frontend_base_url == 'http://localhost:8000' or not frontend_base_url:
                referer = request.META.get('HTTP_REFERER', '')
                if referer:
                    from urllib.parse import urlparse
                    parsed = urlparse(referer)
                    frontend_base_url = f"{parsed.scheme}://{parsed.netloc}"
                else:
                    frontend_base_url = 'http://localhost:8080'
        
        # 生成预约URL
        booking_url = f"{frontend_base_url}/student/quick-booking?seat_id={seat.id}"
        
        return success_response({
            'seat_id': seat.id,
            'seat_number': seat.seat_number,
            'study_room_name': seat.study_room.name,
            'study_room_id': seat.study_room.id,
            'booking_url': booking_url,
            'qr_data': booking_url  # 用于生成二维码
        })
    
    @action(detail=True, methods=['get'])
    def get_checkin_url(self, request, pk=None):
        """获取座位签到URL（用于生成二维码）"""
        from django.conf import settings
        seat = self.get_object()
        
        # 优先使用配置文件中的前端URL
        frontend_base_url = getattr(settings, 'FRONTEND_BASE_URL', None)
        
        # 如果配置文件中没有，则从请求头获取
        if not frontend_base_url:
            frontend_base_url = request.META.get('HTTP_ORIGIN', 'http://localhost:8080')
            
            # 如果是从API请求，可能需要从Referer获取
            if frontend_base_url == 'http://localhost:8000' or not frontend_base_url:
                referer = request.META.get('HTTP_REFERER', '')
                if referer:
                    from urllib.parse import urlparse
                    parsed = urlparse(referer)
                    frontend_base_url = f"{parsed.scheme}://{parsed.netloc}"
                else:
                    frontend_base_url = 'http://localhost:8080'
        
        # 生成签到URL
        checkin_url = f"{frontend_base_url}/student/check-in?seat_id={seat.id}"
        
        return success_response({
            'seat_id': seat.id,
            'seat_number': seat.seat_number,
            'study_room_name': seat.study_room.name,
            'study_room_id': seat.study_room.id,
            'checkin_url': checkin_url,
            'qr_data': checkin_url  # 用于生成二维码
        })


# 预约管理
class BookingViewSet(viewsets.ModelViewSet):
    """预约管理 ViewSet"""
    queryset = Booking.objects.select_related('user', 'seat', 'seat__study_room').all()
    serializer_class = BookingSerializer
    
    def get_serializer_class(self):
        if self.action == 'create':
            return BookingCreateSerializer
        return BookingSerializer
    
    def create(self, request, *args, **kwargs):
        """创建预约"""
        user = request.user
        
        # 检查用户是否被禁用
        if user.is_banned:
            return error_response('您的账号已被禁用，无法预约')
        
        # 检查信用分是否达到预约门槛
        try:
            config = SystemConfig.objects.get(key='credit_score_threshold')
            threshold = int(config.value)
        except:
            threshold = 70
        
        if user.credit_score < threshold:
            return error_response(f'您的信用分（{user.credit_score}分）低于预约所需最低分数（{threshold}分），无法预约')
        
        serializer = self.get_serializer(data=request.data)
        
        # 捕获验证错误并返回友好的错误信息
        try:
            serializer.is_valid(raise_exception=True)
        except Exception as e:
            # 获取验证错误信息
            if hasattr(e, 'detail'):
                if isinstance(e.detail, dict):
                    # 提取第一个字段的错误信息
                    for key, value in e.detail.items():
                        if isinstance(value, list) and len(value) > 0:
                            return error_response(str(value[0]))
                        else:
                            return error_response(str(value))
                elif isinstance(e.detail, list) and len(e.detail) > 0:
                    return error_response(str(e.detail[0]))
                else:
                    return error_response(str(e.detail))
            return error_response('请求参数错误')
        
        seat = serializer.validated_data['seat']
        booking_date = serializer.validated_data['booking_date']
        start_time = serializer.validated_data['start_time']
        end_time = serializer.validated_data['end_time']
        
        # 检查座位是否可用（检查 is_active）
        if not seat.is_active:
            return error_response('该座位已被禁用，无法预约')
        
        # 检查座位模型字段状态（如果是维护中，则不可预约）
        if seat.status == 'maintenance':
            return error_response('该座位正在维护中，无法预约')
        
        # 检查时间冲突
        # 时间段重叠的条件：新预约的开始时间 < 已有预约的结束时间 且 新预约的结束时间 > 已有预约的开始时间
        conflict = Booking.objects.filter(
            seat=seat,
            booking_date=booking_date,
            status__in=['pending', 'confirmed']
        ).filter(
            Q(start_time__lt=end_time) & Q(end_time__gt=start_time)
        ).exists()
        
        if conflict:
            return error_response('该时间段已被预约')
        
        # 检查用户当天是否已有未完成的预约（pending或confirmed）
        # 已完成(completed)、已取消(cancelled)、违规(violated)的预约不计入限制
        user_booking = Booking.objects.filter(
            user=user,
            booking_date=booking_date,
            status__in=['pending', 'confirmed']
        ).exists()
        
        if user_booking:
            return error_response('您当天已有未完成的预约，请先完成当前预约或取消后再预约')
        
        # 创建预约
        try:
            booking = serializer.save(user=user)
        except Exception as e:
            import traceback
            print(f'创建预约时发生错误: {str(e)}')
            print(traceback.format_exc())
            return error_response(f'创建预约失败: {str(e)}', code=500)
        
        return success_response(
            BookingSerializer(booking).data,
            '预约成功'
        )
    
    def list(self, request, *args, **kwargs):
        """获取预约列表"""
        queryset = self.filter_queryset(self.get_queryset())
        
        # 仅学生能看到自己的预约
        if request.user.role == 'student':
            queryset = queryset.filter(user=request.user)
        
        # 状态筛选
        booking_status = request.query_params.get('status', None)
        if booking_status:
            queryset = queryset.filter(status=booking_status)
        
        # 日期筛选
        booking_date = request.query_params.get('date', None)
        if booking_date:
            queryset = queryset.filter(booking_date=booking_date)
        
        serializer = self.get_serializer(queryset, many=True)
        return success_response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def check_in(self, request, pk=None):
        """签到"""
        booking = self.get_object()
        
        if booking.user != request.user:
            return error_response('无权操作此预约', code=403)
        
        if booking.status != 'pending':
            return error_response('该预约不能签到')
        
        # 检查是否在预约时间范围内
        now = timezone.now()
        booking_datetime = datetime.combine(booking.booking_date, booking.start_time)
        
        # 可以提前15分钟签到
        if now < booking_datetime - timedelta(minutes=15):
            return error_response('签到时间未到')
        
        # 超过开始时间30分钟视为违约，根据迟到时间分级扣分
        if now > booking_datetime + timedelta(minutes=30):
            # 计算迟到时间（分钟）
            late_minutes = (now - booking_datetime).total_seconds() / 60
            
            # 根据迟到时间确定扣分
            if late_minutes > 30:
                try:
                    config = SystemConfig.objects.get(key='no_show_penalty_30_plus')
                    penalty_score = int(config.value)
                except:
                    penalty_score = 15
                penalty_desc = f'超过预约开始时间30分钟以上未签到，扣除{penalty_score}分信用分'
            else:
                # 这个分支不会执行，因为外层已经判断 > 30分钟
                penalty_score = 15
                penalty_desc = '超过预约开始时间30分钟未签到'
            
            booking.status = 'violated'
            booking.save()
            
            # 创建违规记录
            ViolationRecord.objects.create(
                user=booking.user,
                booking=booking,
                violation_type='no_show',
                description=penalty_desc
            )
            
            # 扣除信用分和增加违规次数
            user = booking.user
            user.credit_score = max(0, user.credit_score - penalty_score)
            user.violation_count += 1
            
            # 检查是否需要禁用
            try:
                config = SystemConfig.objects.get(key='violation_threshold')
                threshold = int(config.value)
            except:
                threshold = 3
            
            if user.violation_count >= threshold:
                user.is_banned = True
                user.ban_until = timezone.now() + timedelta(days=1)
            
            user.save()
            
            return error_response(f'签到超时，预约已取消，扣除{penalty_score}分信用分，当前信用分：{user.credit_score}分')
        
        # 10-20分钟内签到，扣除3分
        elif now > booking_datetime + timedelta(minutes=10):
            try:
                config = SystemConfig.objects.get(key='no_show_penalty_10_20')
                penalty_score = int(config.value)
            except:
                penalty_score = 3
            
            user = booking.user
            user.credit_score = max(0, user.credit_score - penalty_score)
            user.save()
            
            # 创建违规记录
            ViolationRecord.objects.create(
                user=booking.user,
                booking=booking,
                violation_type='late',
                description=f'预约开始10-20分钟内签到，扣除{penalty_score}分信用分'
            )
            
            booking.status = 'confirmed'
            booking.check_in_time = now
            booking.save()
            
            return success_response(
                BookingSerializer(booking).data,
                f'签到成功，但您迟到了，扣除{penalty_score}分信用分，当前信用分：{user.credit_score}分'
            )
        
        # 0-10分钟内签到，加2分（正常签到）
        elif now > booking_datetime:
            reward_score = 2
            user = booking.user
            user.credit_score = min(100, user.credit_score + reward_score)  # 上限100分
            user.save()
            
            booking.status = 'confirmed'
            booking.check_in_time = now
            booking.save()
            
            return success_response(
                BookingSerializer(booking).data,
                f'签到成功，奖励{reward_score}分信用分，当前信用分：{user.credit_score}分'
            )
        
        # 提前15分钟-准时签到，加3分（正常签到）
        booking.status = 'confirmed'
        booking.check_in_time = now
        booking.save()
        
        reward_score = 3
        user = booking.user
        user.credit_score = min(100, user.credit_score + reward_score)  # 上限100分
        user.save()
        
        return success_response(
            BookingSerializer(booking).data,
            f'签到成功，奖励{reward_score}分信用分，当前信用分：{user.credit_score}分'
        )
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """取消预约"""
        booking = self.get_object()
        
        if booking.user != request.user:
            return error_response('无权操作此预约', code=403)
        
        if booking.status not in ['pending']:
            return error_response('该预约不能取消')
        
        # 检查是否在预约开始前
        now = timezone.now()
        booking_datetime = datetime.combine(booking.booking_date, booking.start_time)
        
        if now >= booking_datetime:
            return error_response('预约已开始，无法取消')
        
        booking.status = 'cancelled'
        booking.save()
        
        return success_response(
            BookingSerializer(booking).data,
            '预约已取消'
        )
    
    @action(detail=True, methods=['post'])
    def check_out(self, request, pk=None):
        """签退"""
        booking = self.get_object()
        
        if booking.user != request.user:
            return error_response('无权操作此预约', code=403)
        
        if booking.status != 'confirmed':
            return error_response('该预约不能签退')
        
        # 检查是否已签到
        if not booking.check_in_time:
            return error_response('请先签到')
        
        # 检查是否在预约时间范围内
        now = timezone.now()
        booking_end_datetime = datetime.combine(booking.booking_date, booking.end_time)
        
        # 如果提前签退超过30分钟，记录为违规
        if now < booking_end_datetime - timedelta(minutes=30):
            # 创建违规记录
            ViolationRecord.objects.create(
                user=booking.user,
                booking=booking,
                violation_type='early_leave',
                description='提前签退超过30分钟'
            )
            
            # 增加用户违规次数
            user = booking.user
            user.violation_count += 1
            
            # 检查是否需要禁用
            try:
                config = SystemConfig.objects.get(key='violation_threshold')
                threshold = int(config.value)
            except:
                threshold = 3
            
            if user.violation_count >= threshold:
                user.is_banned = True
                user.ban_until = timezone.now() + timedelta(days=1)
            
            user.save()
        
        booking.status = 'completed'
        booking.check_out_time = now
        booking.save()
        
        return success_response(
            BookingSerializer(booking).data,
            '签退成功'
        )
    
    @action(detail=True, methods=['post'])
    def temp_leave(self, request, pk=None):
        """临时离开"""
        booking = self.get_object()
        
        if booking.user != request.user:
            return error_response('无权操作此预约', code=403)
        
        if booking.status != 'confirmed':
            return error_response('该预约不能申请临时离开')
        
        if booking.is_temp_leave:
            return error_response('您已在临时离开状态，请点击“继续使用”后再操作')
        
        # 检查临时离开次数限制
        try:
            config = SystemConfig.objects.get(key='temp_leave_limit')
            temp_leave_limit = int(config.value)
        except:
            temp_leave_limit = 1
        
        if booking.temp_leave_count >= temp_leave_limit:
            return error_response(f'您已达到临时离开次数上限（{temp_leave_limit}次）')
        
        # 设置临时离开状态
        booking.is_temp_leave = True
        booking.temp_leave_time = timezone.now()
        booking.temp_leave_count += 1
        booking.save()
        
        return success_response(
            BookingSerializer(booking).data,
            f'临时离开申请成功，请在15分钟内返回并点击“继续使用”'
        )
    
    @action(detail=True, methods=['post'])
    def continue_use(self, request, pk=None):
        """继续使用（从临时离开返回）"""
        booking = self.get_object()
        
        if booking.user != request.user:
            return error_response('无权操作此预约', code=403)
        
        if booking.status != 'confirmed':
            return error_response('该预约不能继续使用')
        
        if not booking.is_temp_leave:
            return error_response('您当前不在临时离开状态')
        
        # 检查是否超时
        now = timezone.now()
        
        # 获取临时离开时长配置
        try:
            config = SystemConfig.objects.get(key='temp_leave_duration')
            temp_leave_duration = int(config.value)
        except:
            temp_leave_duration = 15
        
        leave_duration = (now - booking.temp_leave_time).total_seconds() / 60
        
        if leave_duration > temp_leave_duration:
            # 超时，记录违规，扣除信用分，并释放座位
            try:
                config = SystemConfig.objects.get(key='temp_leave_penalty')
                penalty_score = int(config.value)
            except:
                penalty_score = 10
            
            # 创建违规记录
            ViolationRecord.objects.create(
                user=booking.user,
                booking=booking,
                violation_type='temp_leave_timeout',
                description=f'临时离开超时{int(leave_duration)}分钟，座位已释放，扣除{penalty_score}分信用分'
            )
            
            # 扣除信用分
            user = booking.user
            user.credit_score = max(0, user.credit_score - penalty_score)
            user.violation_count += 1
            user.save()
            
            # 释放座位：将预约状态改为violated，取消临时离开状态
            booking.status = 'violated'
            booking.is_temp_leave = False
            booking.save()
            
            return error_response(
                f'临时离开超时15分钟，座位已被释放，已扣除{penalty_score}分信用分，当前信用分：{user.credit_score}分'
            )
        
        # 未超时，正常返回
        booking.is_temp_leave = False
        booking.save()
        
        return success_response(
            BookingSerializer(booking).data,
            '欢迎回来，继续使用座位'
        )


# 违规记录管理
class ViolationRecordViewSet(viewsets.ModelViewSet):
    """违规记录管理 ViewSet"""
    queryset = ViolationRecord.objects.select_related('user', 'booking').all()
    serializer_class = ViolationRecordSerializer
    
    def list(self, request, *args, **kwargs):
        """获取违规记录列表"""
        queryset = self.filter_queryset(self.get_queryset())
        
        # 学生只能看到自己的违规记录
        if request.user.role == 'student':
            queryset = queryset.filter(user=request.user)
        
        # 用户筛选
        user_id = request.query_params.get('user', None)
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        
        serializer = self.get_serializer(queryset, many=True)
        return success_response(serializer.data)
    
    def create(self, request, *args, **kwargs):
        """创建违规记录 - 支持自定义扣分"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        
        # 增加用户违规次数
        user = serializer.instance.user
        user.violation_count += 1
        
        # 处理自定义扣分
        penalty_score = request.data.get('penalty_score', 0)
        if penalty_score and int(penalty_score) > 0:
            penalty_score = int(penalty_score)
            user.credit_score = max(0, user.credit_score - penalty_score)
            
            # 更新描述，添加扣分信息
            current_description = serializer.instance.description or ''
            if '扣除' not in current_description:
                serializer.instance.description = f'{current_description}，扣除{penalty_score}分信用分'
                serializer.instance.save()
        
        # 检查是否需要封禁
        try:
            from django.utils import timezone
            from datetime import timedelta
            config = SystemConfig.objects.get(key='violation_threshold')
            threshold = int(config.value)
        except:
            threshold = 3
        
        if user.violation_count >= threshold:
            user.is_banned = True
            user.ban_until = timezone.now() + timedelta(days=1)
        
        user.save()
        
        return success_response(serializer.data, '违规记录创建成功')
    
    def destroy(self, request, *args, **kwargs):
        """删除违规记录"""
        instance = self.get_object()
        self.perform_destroy(instance)
        return success_response(None, '违规记录删除成功')


# 系统配置管理
class SystemConfigViewSet(viewsets.ModelViewSet):
    """系统配置管理 ViewSet"""
    queryset = SystemConfig.objects.all()
    serializer_class = SystemConfigSerializer
    permission_classes = [IsAuthenticated]
    
    def get_permissions(self):
        """只有管理员可以修改配置"""
        if self.action in ['update', 'partial_update', 'create', 'destroy']:
            # 修改操作需要管理员权限
            return [IsAuthenticated()]
        # 查看操作只需要登录
        return [IsAuthenticated()]
    
    def update(self, request, *args, **kwargs):
        """更新系统配置 - 仅管理员"""
        if request.user.role != 'admin':
            return error_response('只有管理员可以修改系统配置', code=403)
        
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return success_response(serializer.data, '配置更新成功')
    
    def list(self, request, *args, **kwargs):
        """获取系统配置列表"""
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return success_response(serializer.data)


# 数据统计接口
@api_view(['GET'])
def statistics(request):
    """
    获取数据统计
    包含：今日预约、自习室使用率、高峰时段、各自习室使用率等
    """
    from datetime import datetime, timedelta
    from collections import defaultdict
    
    today = date.today()
    
    # 今日预约统计
    today_bookings = Booking.objects.filter(booking_date=today)
    total_bookings = today_bookings.count()
    pending_bookings = today_bookings.filter(status='pending').count()
    confirmed_bookings = today_bookings.filter(status='confirmed').count()
    
    # 自习室统计
    total_rooms = StudyRoom.objects.filter(is_active=True).count()
    total_seats = Seat.objects.filter(is_active=True).count()
    
    # 实时计算可用座位数
    occupied_seat_ids = Booking.objects.filter(
        booking_date=today,
        status__in=['pending', 'confirmed']
    ).values_list('seat_id', flat=True).distinct()
    available_seats = total_seats - len(list(occupied_seat_ids))
    
    # 用户统计
    total_students = User.objects.filter(role='student').count()
    
    # 违规统计
    total_violations = ViolationRecord.objects.count()
    
    # 各自习室使用率统计（近7天）
    seven_days_ago = today - timedelta(days=6)
    room_usage_stats = []
    
    for room in StudyRoom.objects.filter(is_active=True).order_by('building', 'floor', 'name'):
        # 统计该自习室近7天的预约次数
        booking_count = Booking.objects.filter(
            seat__study_room=room,
            booking_date__gte=seven_days_ago,
            booking_date__lte=today
        ).count()
        
        # 计算使用率（预约次数 / (座位数 * 7天)）
        max_possible = room.total_seats * 7 if room.total_seats > 0 else 1
        usage_rate = round((booking_count / max_possible) * 100, 2) if max_possible > 0 else 0
        
        room_usage_stats.append({
            'name': room.name,
            'building': room.building,
            'floor': room.floor,
            'usage_rate': usage_rate,
            'booking_count': booking_count
        })
    
    # 高峰时段统计（近7天的预约时段分布）
    peak_hours_data = defaultdict(int)
    
    bookings_recent = Booking.objects.filter(
        booking_date__gte=seven_days_ago,
        booking_date__lte=today
    ).values('start_time')
    
    for booking in bookings_recent:
        hour = booking['start_time'].hour
        peak_hours_data[hour] += 1
    
    # 转换为列表格式，按小时排序
    peak_hours = [
        {
            'hour': f'{hour:02d}:00',
            'count': peak_hours_data.get(hour, 0)
        }
        for hour in range(24)
    ]
    
    # 近7天预约趋势
    daily_bookings = []
    for i in range(7):
        day = today - timedelta(days=6-i)
        count = Booking.objects.filter(booking_date=day).count()
        daily_bookings.append({
            'date': day.strftime('%m-%d'),
            'count': count
        })
    
    return success_response({
        'today_bookings': {
            'total': total_bookings,
            'pending': pending_bookings,
            'confirmed': confirmed_bookings
        },
        'rooms': {
            'total_rooms': total_rooms,
            'total_seats': total_seats,
            'available_seats': available_seats,
            'usage_rate': round((total_seats - available_seats) / total_seats * 100, 2) if total_seats > 0 else 0
        },
        'users': {
            'total_students': total_students
        },
        'violations': {
            'total': total_violations
        },
        'room_usage_stats': room_usage_stats,  # 各自习室使用率
        'peak_hours': peak_hours,  # 高峰时段
        'daily_bookings': daily_bookings  # 近7天预约趋势
    })


# 通知管理
class NotificationViewSet(viewsets.ModelViewSet):
    """通知管理 ViewSet"""
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    
    def get_queryset(self):
        """学生只能看到自己的通知"""
        if self.request.user.role == 'student':
            return Notification.objects.filter(user=self.request.user)
        return Notification.objects.all()
    
    def list(self, request, *args, **kwargs):
        """获取通知列表"""
        queryset = self.filter_queryset(self.get_queryset())
        
        # 类型筛选
        notification_type = request.query_params.get('type', None)
        if notification_type:
            queryset = queryset.filter(type=notification_type)
        
        # 已读/未读筛选
        is_read = request.query_params.get('is_read', None)
        if is_read is not None:
            queryset = queryset.filter(is_read=is_read.lower() == 'true')
        
        serializer = self.get_serializer(queryset, many=True)
        return success_response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """标记为已读"""
        notification = self.get_object()
        
        if notification.user != request.user and request.user.role != 'admin':
            return error_response('无权操作此通知', code=403)
        
        notification.is_read = True
        notification.save()
        
        return success_response(
            NotificationSerializer(notification).data,
            '已标记为已读'
        )
    
    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        """标记所有为已读"""
        Notification.objects.filter(
            user=request.user,
            is_read=False
        ).update(is_read=True)
        
        return success_response(message='已标记所有通知为已读')
    
    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        """获取未读数量"""
        count = Notification.objects.filter(
            user=request.user,
            is_read=False
        ).count()
        
        return success_response({'count': count})


# 清理申请管理
class CleanupRequestViewSet(viewsets.ModelViewSet):
    """清理申请管理 ViewSet"""
    queryset = CleanupRequest.objects.select_related('user', 'seat__study_room', 'handler').all()
    serializer_class = CleanupRequestSerializer
    
    def get_serializer_class(self):
        if self.action == 'create':
            return CleanupRequestCreateSerializer
        return CleanupRequestSerializer
    
    def get_queryset(self):
        """学生只能看到自己的申请"""
        if self.request.user.role == 'student':
            return CleanupRequest.objects.filter(user=self.request.user)
        return CleanupRequest.objects.all()
    
    def create(self, request, *args, **kwargs):
        """创建清理申请"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # 保存申请
        cleanup_request = serializer.save(user=request.user)
        
        # 创建管理员通知（给所有管理员发送）
        admin_users = User.objects.filter(role='admin', is_active=True)
        for admin in admin_users:
            Notification.objects.create(
                user=admin,
                type='cleanup_notice',
                title='新的清理申请',
                content=f'学生 {request.user.name}({request.user.username}) 申请清理座位：{cleanup_request.seat}\n申请原因：{cleanup_request.reason or "无"}'
            )
        
        return success_response(
            CleanupRequestSerializer(cleanup_request).data,
            '申请已提交，请等待管理员处理'
        )
    
    def list(self, request, *args, **kwargs):
        """获取清理申请列表"""
        queryset = self.filter_queryset(self.get_queryset())
        
        # 状态筛选
        status_filter = request.query_params.get('status', None)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        serializer = self.get_serializer(queryset, many=True)
        return success_response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def accept(self, request, pk=None):
        """受理申请"""
        cleanup_request = self.get_object()
        
        if request.user.role != 'admin':
            return error_response('只有管理员可以处理申请', code=403)
        
        if cleanup_request.status != 'pending':
            return error_response('该申请已被处理')
        
        handler_note = request.data.get('handler_note', '')
        
        cleanup_request.status = 'accepted'
        cleanup_request.handler = request.user
        cleanup_request.handler_note = handler_note
        cleanup_request.handled_at = timezone.now()
        cleanup_request.save()
        
        # 通知申请人
        Notification.objects.create(
            user=cleanup_request.user,
            type='cleanup_notice',
            title='清理申请已受理',
            content=f'您的清理申请已被管理员受理。\n座位：{cleanup_request.seat}\n处理人：{request.user.name}\n备注：{handler_note or "无"}'
        )
        
        return success_response(
            CleanupRequestSerializer(cleanup_request).data,
            '已受理该申请'
        )
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """拒绝申请"""
        cleanup_request = self.get_object()
        
        if request.user.role != 'admin':
            return error_response('只有管理员可以处理申请', code=403)
        
        if cleanup_request.status != 'pending':
            return error_response('该申请已被处理')
        
        handler_note = request.data.get('handler_note', '')
        
        cleanup_request.status = 'rejected'
        cleanup_request.handler = request.user
        cleanup_request.handler_note = handler_note
        cleanup_request.handled_at = timezone.now()
        cleanup_request.save()
        
        # 通知申请人
        Notification.objects.create(
            user=cleanup_request.user,
            type='cleanup_notice',
            title='清理申请已拒绝',
            content=f'您的清理申请已被拒绝。\n座位：{cleanup_request.seat}\n处理人：{request.user.name}\n原因：{handler_note or "无"}'
        )
        
        return success_response(
            CleanupRequestSerializer(cleanup_request).data,
            '已拒绝该申请'
        )
