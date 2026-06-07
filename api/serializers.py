from rest_framework import serializers
from .models import User, StudyRoom, Seat, Booking, ViolationRecord, SystemConfig, Notification, CleanupRequest
import hashlib


# 用户序列化器
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'name', 'role', 'phone', 'email', 
                  'credit_score', 'violation_count', 'is_banned', 'ban_until', 'created_at']
        read_only_fields = ['id', 'violation_count', 'created_at']


# 用户注册/创建序列化器
class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)
    
    class Meta:
        model = User
        fields = ['username', 'password', 'name', 'role', 'phone', 'email']
    
    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        # MD5 加密密码
        user.password = hashlib.md5(password.encode()).hexdigest()
        user.save()
        return user


# 自习室序列化器
class StudyRoomSerializer(serializers.ModelSerializer):
    # 实时计算的可用座位数（基于今日预约状态）
    real_available_seats = serializers.SerializerMethodField()
    # 实时计算的总座位数（包含所有状态的座位，包括不可用状态）
    real_total_seats = serializers.SerializerMethodField()
    image = serializers.SerializerMethodField()
    
    class Meta:
        model = StudyRoom
        fields = '__all__'
    
    def get_image(self, obj):
        """返回图片URL，确保格式正确"""
        if not obj.image:
            return None
        
        # 如果已经是完整URL（http://或https://），直接返回
        if obj.image.startswith('http://') or obj.image.startswith('https://'):
            return obj.image
        
        # 如果是相对路径，确保以/media/开头
        # 处理各种可能的格式：
        # - media/study_rooms/xxx.jpg -> /media/study_rooms/xxx.jpg
        # - /media/study_rooms/xxx.jpg -> /media/study_rooms/xxx.jpg
        # - study_rooms/xxx.jpg -> /media/study_rooms/xxx.jpg
        
        image_path = obj.image.strip()
        
        # 如果已经以/开头，检查是否以/media/开头
        if image_path.startswith('/'):
            if not image_path.startswith('/media/'):
                # 如果以/开头但不是/media/，可能需要添加/media/
                if image_path.startswith('/study_rooms/'):
                    return '/media' + image_path
                return image_path
            return image_path
        else:
            # 如果不以/开头，添加/media/前缀
            if image_path.startswith('media/'):
                return '/' + image_path
            elif image_path.startswith('study_rooms/'):
                return '/media/' + image_path
            else:
                return '/media/' + image_path
    
    def get_real_total_seats(self, obj):
        """
        实时计算总座位数（包含所有状态的座位，包括不可用状态）
        """
        return obj.seats.count()
    
    def get_real_available_seats(self, obj):
        """
        实时计算当前可用座位数
        基于今日预约情况动态统计，确保拥挤度准确
        """
        from datetime import date
        
        # 获取该自习室的所有激活座位
        total_seats = obj.seats.filter(is_active=True).count()
        if total_seats == 0:
            return 0
        
        # 获取今日有效预约的座位数
        today = date.today()
        occupied_seat_ids = Booking.objects.filter(
            seat__study_room=obj,
            booking_date=today,
            status__in=['pending', 'confirmed']
        ).values_list('seat_id', flat=True).distinct()
        
        occupied_count = len(list(occupied_seat_ids))
        available_count = total_seats - occupied_count
        
        return available_count


# 座位序列化器
class SeatSerializer(serializers.ModelSerializer):
    study_room_name = serializers.CharField(source='study_room.name', read_only=True)
    building = serializers.CharField(source='study_room.building', read_only=True)
    floor = serializers.IntegerField(source='study_room.floor', read_only=True)
    status = serializers.SerializerMethodField()
    
    class Meta:
        model = Seat
        fields = ['id', 'study_room', 'study_room_name', 'building', 'floor',
                  'seat_number', 'status', 'has_power', 'has_lamp', 
                  'description', 'is_active', 'created_at']
    
    def get_status(self, obj):
        """根据当天预约情况动态计算座位状态"""
        from datetime import date
        from django.db.models import Q
        
        # 检查今天是否有有效预约
        today = date.today()
        booking = Booking.objects.filter(
            seat=obj,
            booking_date=today,
            status__in=['pending', 'confirmed']
        ).first()
        
        if not booking:
            return 'available'
        
        # 如果预约处于临时离开状态，返回 temp_leave
        if booking.is_temp_leave:
            return 'temp_leave'
        
        return 'occupied'


# 预约序列化器
class BookingSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.name', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    seat_number = serializers.CharField(source='seat.seat_number', read_only=True)
    study_room_name = serializers.CharField(source='seat.study_room.name', read_only=True)
    building = serializers.CharField(source='seat.study_room.building', read_only=True)
    floor = serializers.IntegerField(source='seat.study_room.floor', read_only=True)
    
    class Meta:
        model = Booking
        fields = ['id', 'user', 'user_name', 'username', 'seat', 'seat_number', 
                  'study_room_name', 'building', 'floor', 'booking_date', 
                  'start_time', 'end_time', 'status', 'check_in_time', 
                  'check_out_time', 'temp_leave_count', 'is_temp_leave', 
                  'temp_leave_time', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


# 预约创建序列化器
class BookingCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = ['seat', 'booking_date', 'start_time', 'end_time']
    
    def validate(self, data):
        # 验证预约时长不超过2小时
        from datetime import datetime, timedelta, date, time
        
        try:
            # 确保日期和时间是正确类型
            booking_date = data.get('booking_date')
            start_time = data.get('start_time')
            end_time = data.get('end_time')
            
            # 如果传入的是字符串，尝试转换
            if isinstance(booking_date, str):
                booking_date = date.fromisoformat(booking_date)
            if isinstance(start_time, str):
                # 处理 'HH:MM:SS' 格式
                time_parts = start_time.split(':')
                start_time = time(int(time_parts[0]), int(time_parts[1]), int(time_parts[2]) if len(time_parts) > 2 else 0)
            if isinstance(end_time, str):
                # 处理 'HH:MM:SS' 格式
                time_parts = end_time.split(':')
                end_time = time(int(time_parts[0]), int(time_parts[1]), int(time_parts[2]) if len(time_parts) > 2 else 0)
            
            start = datetime.combine(booking_date, start_time)
            end = datetime.combine(booking_date, end_time)
            duration = (end - start).total_seconds() / 3600
            
            if duration <= 0:
                raise serializers.ValidationError('哎呀，结束时间必须晚于开始时间哦！请重新选择时间段。')
            
            if duration > 2:
                # 计算实际时长，提供更具体的信息
                hours = int(duration)
                minutes = int((duration - hours) * 60)
                duration_str = f'{hours}小时{minutes}分钟' if minutes > 0 else f'{hours}小时'
                raise serializers.ValidationError(
                    f'抱歉，您选择的时间段为 {duration_str}，超过了单次预约2小时的限制。'
                    f'建议您调整为2小时以内，让更多同学有机会使用座位哦！'
                )
            
            # 更新 data 以确保类型正确
            data['booking_date'] = booking_date
            data['start_time'] = start_time
            data['end_time'] = end_time
            
        except ValueError as e:
            raise serializers.ValidationError(f'时间格式错误: {str(e)}')
        except Exception as e:
            raise serializers.ValidationError(f'验证失败: {str(e)}')
        
        return data


# 违规记录序列化器
class ViolationRecordSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.name', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = ViolationRecord
        fields = ['id', 'user', 'user_name', 'username', 'booking', 
                  'violation_type', 'description', 'created_at']
        read_only_fields = ['id', 'created_at']


# 系统配置序列化器
class SystemConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = SystemConfig
        fields = '__all__'


# 通知序列化器
class NotificationSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.name', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    
    class Meta:
        model = Notification
        fields = ['id', 'user', 'user_name', 'username', 'booking', 'type', 
                  'type_display', 'title', 'content', 'is_read', 'created_at']
        read_only_fields = ['id', 'created_at']


# 清理申请序列化器
class CleanupRequestSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.name', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    seat_number = serializers.CharField(source='seat.seat_number', read_only=True)
    study_room_name = serializers.CharField(source='seat.study_room.name', read_only=True)
    building = serializers.CharField(source='seat.study_room.building', read_only=True)
    floor = serializers.IntegerField(source='seat.study_room.floor', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    handler_name = serializers.CharField(source='handler.name', read_only=True, allow_null=True)
    
    class Meta:
        model = CleanupRequest
        fields = ['id', 'user', 'user_name', 'username', 'seat', 'seat_number', 
                  'study_room_name', 'building', 'floor', 'reason', 'status', 
                  'status_display', 'handler', 'handler_name', 'handler_note', 
                  'created_at', 'handled_at']
        read_only_fields = ['id', 'created_at', 'handled_at']


# 清理申请创建序列化器
class CleanupRequestCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CleanupRequest
        fields = ['seat', 'reason']
