from __future__ import absolute_import, unicode_literals
from celery import shared_task
from api.models import User, Booking, ViolationRecord, SystemConfig, Notification
from django.utils import timezone
from datetime import datetime, timedelta, date


@shared_task
def restore_credit_score():
    """每日恢复用户信用分"""
    users_to_update = User.objects.filter(credit_score__lt=100)
    
    updated_count = 0
    for user in users_to_update:
        user.credit_score = min(100, user.credit_score + 1)
        user.save()
        updated_count += 1
    
    return f'成功恢复 {updated_count} 个用户的信用分'


@shared_task
def check_timeout_bookings():
    """检查并处理超时预约"""
    from django.conf import settings
    
    # 获取当前时间（不带时区，因为USE_TZ=False）
    if settings.USE_TZ:
        now = timezone.now()
    else:
        now = datetime.now()
    
    today = now.date() if isinstance(now, datetime) else date.today()
    
    # 1. 处理超时未签到的预约（30分钟以上）
    pending_bookings = Booking.objects.filter(
        status='pending',
        booking_date=today
    )
    
    no_show_count = 0
    for booking in pending_bookings:
        # 合并日期和时间
        booking_datetime = datetime.combine(booking.booking_date, booking.start_time)
        
        # 超过开始时间30分钟未签到
        if now > booking_datetime + timedelta(minutes=30):
            # 获取扣分配置
            try:
                config = SystemConfig.objects.get(key='no_show_penalty_30_plus')
                penalty_score = int(config.value)
            except:
                penalty_score = 15
            
            # 更新预约状态
            booking.status = 'violated'
            booking.save()
            
            # 创建违规记录
            ViolationRecord.objects.create(
                user=booking.user,
                booking=booking,
                violation_type='no_show',
                description=f'超过预约开始时间30分钟未签到，系统自动取消，扣除{penalty_score}分信用分'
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
            no_show_count += 1
    
    # 2. 处理临时离开超时的预约（15分钟以上）
    temp_leave_bookings = Booking.objects.filter(
        status='confirmed',
        is_temp_leave=True,
        booking_date=today
    )
    
    temp_leave_timeout_count = 0
    for booking in temp_leave_bookings:
        if booking.temp_leave_time:
            # 获取临时离开时长配置
            try:
                config = SystemConfig.objects.get(key='temp_leave_duration')
                temp_leave_duration = int(config.value)
            except:
                temp_leave_duration = 15
            
            leave_duration = (now - booking.temp_leave_time).total_seconds() / 60
            
            # 超过临时离开时长
            if leave_duration > temp_leave_duration:
                # 获取扣分配置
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
                    description=f'临时离开超时{int(leave_duration)}分钟，系统自动释放座位，扣除{penalty_score}分信用分'
                )
                
                # 扣除信用分和增加违规次数
                user = booking.user
                user.credit_score = max(0, user.credit_score - penalty_score)
                user.violation_count += 1
                user.save()
                
                # 释放座位：将预约状态改为violated
                booking.status = 'violated'
                booking.is_temp_leave = False
                booking.save()
                
                temp_leave_timeout_count += 1
    
    return f'处理完成：{no_show_count}个超时未签到，{temp_leave_timeout_count}个临时离开超时'


@shared_task
def send_timeout_reminders():
    """发送超时提醒"""
    from django.conf import settings
    
    # 获取当前时间
    if settings.USE_TZ:
        now = timezone.now()
    else:
        now = datetime.now()
    
    today = now.date() if isinstance(now, datetime) else date.today()
    
    # 1. 签到提醒：预约开始前10分钟提醒
    upcoming_bookings = Booking.objects.filter(
        status='pending',
        booking_date=today
    )
    
    booking_reminder_count = 0
    for booking in upcoming_bookings:
        booking_datetime = datetime.combine(booking.booking_date, booking.start_time)
        time_diff = (booking_datetime - now).total_seconds() / 60
        
        # 距离预约开始8-10分钟，发送提醒（避免重复发送）
        if 8 <= time_diff <= 10:
            # 检查是否已发送过提醒
            existing_notification = Notification.objects.filter(
                user=booking.user,
                booking=booking,
                type='checkin_reminder',
                created_at__gte=now - timedelta(minutes=15)
            ).exists()
            
            if not existing_notification:
                Notification.objects.create(
                    user=booking.user,
                    booking=booking,
                    type='checkin_reminder',
                    title='签到提醒',
                    content=f'您的预约即将开始！\n座位：{booking.seat}\n时间：{booking.start_time.strftime("%H:%M")}-{booking.end_time.strftime("%H:%M")}\n请在预约开始后30分钟内完成签到，否则将被扣除信用分。'
                )
                booking_reminder_count += 1
    
    # 2. 过时签到警告：预约开始后10-30分钟还未签到
    late_bookings = Booking.objects.filter(
        status='pending',
        booking_date=today
    )
    
    late_warning_count = 0
    for booking in late_bookings:
        booking_datetime = datetime.combine(booking.booking_date, booking.start_time)
        time_diff = (now - booking_datetime).total_seconds() / 60
        
        # 过旰10-12分钟，发送警告
        if 10 <= time_diff <= 12:
            existing_notification = Notification.objects.filter(
                user=booking.user,
                booking=booking,
                type='violation_notice',
                created_at__gte=now - timedelta(minutes=5)
            ).exists()
            
            if not existing_notification:
                # 获取扣分配置
                try:
                    config = SystemConfig.objects.get(key='no_show_penalty_10_30')
                    penalty = int(config.value)
                except:
                    penalty = 5
                
                Notification.objects.create(
                    user=booking.user,
                    booking=booking,
                    type='violation_notice',
                    title='签到超时警告',
                    content=f'您的预约已过时{int(time_diff)}分钟未签到！\n座位：{booking.seat}\n当前将扣除{penalty}分信用分。\n如果30分钟内仍未签到，将扣除15分并取消预约！'
                )
                late_warning_count += 1
    
    # 3. 临时离开提醒：临时离开12分钟时提醒
    temp_leave_bookings = Booking.objects.filter(
        status='confirmed',
        is_temp_leave=True,
        booking_date=today
    )
    
    temp_leave_reminder_count = 0
    for booking in temp_leave_bookings:
        if booking.temp_leave_time:
            leave_duration = (now - booking.temp_leave_time).total_seconds() / 60
            
            # 临时离开12-13分钟，发送提醒
            if 12 <= leave_duration <= 13:
                existing_notification = Notification.objects.filter(
                    user=booking.user,
                    booking=booking,
                    type='temp_leave_reminder',
                    created_at__gte=now - timedelta(minutes=5)
                ).exists()
                
                if not existing_notification:
                    # 获取扣分配置
                    try:
                        config = SystemConfig.objects.get(key='temp_leave_penalty')
                        penalty = int(config.value)
                    except:
                        penalty = 10
                    
                    Notification.objects.create(
                        user=booking.user,
                        booking=booking,
                        type='temp_leave_reminder',
                        title='临时离开超时提醒',
                        content=f'您已临时离开{int(leave_duration)}分钟！\n座位：{booking.seat}\n请尽快返回并点击“继续使用”，否则超过15分钟将扣除{penalty}分信用分并释放座位！'
                    )
                    temp_leave_reminder_count += 1
    
    return f'提醒完成：{booking_reminder_count}个预约提醒，{late_warning_count}个过时警告，{temp_leave_reminder_count}个临时离开提醒'
