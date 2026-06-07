from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
import hashlib


# 用户管理器
class UserManager(BaseUserManager):
    def create_user(self, username, password=None, **extra_fields):
        """创建普通用户"""
        if not username:
            raise ValueError('用户必须有用户名')
        user = self.model(username=username, **extra_fields)
        # 使用 MD5 加密密码
        if password:
            user.password = hashlib.md5(password.encode()).hexdigest()
        user.save(using=self._db)
        return user

    def create_superuser(self, username, password=None, **extra_fields):
        """创建超级用户"""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'admin')
        return self.create_user(username, password, **extra_fields)


# 1. 用户表（学生 + 管理员）
class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = [
        ('student', '学生'),
        ('admin', '管理员'),
    ]
    
    username = models.CharField('用户名/学号', max_length=50, unique=True)
    name = models.CharField('姓名', max_length=50, blank=True, null=True)
    role = models.CharField('角色', max_length=10, choices=ROLE_CHOICES, default='student')
    phone = models.CharField('手机号', max_length=11, blank=True, null=True)
    email = models.EmailField('邮箱', blank=True, null=True)
    credit_score = models.IntegerField('信用分', default=100)
    violation_count = models.IntegerField('违规次数', default=0)
    is_banned = models.BooleanField('是否被禁用', default=False)
    ban_until = models.DateTimeField('禁用截止时间', blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    is_active = models.BooleanField('是否激活', default=True)
    is_staff = models.BooleanField('是否员工', default=False)
    
    objects = UserManager()
    
    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = []
    
    class Meta:
        db_table = 'user'
        verbose_name = '用户'
        verbose_name_plural = verbose_name
    
    def __str__(self):
        return self.username


# 2. 自习室表
class StudyRoom(models.Model):
    name = models.CharField('自习室名称', max_length=100)
    building = models.CharField('楼栋', max_length=50)
    floor = models.IntegerField('楼层')
    total_seats = models.IntegerField('总座位数', default=0)
    available_seats = models.IntegerField('可用座位数', default=0)
    description = models.TextField('描述', blank=True, null=True)
    image = models.CharField('自习室图片URL', max_length=500, blank=True, null=True)
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'study_room'
        verbose_name = '自习室'
        verbose_name_plural = verbose_name
        ordering = ['building', 'floor', 'name']
    
    def __str__(self):
        return f"{self.building}-{self.floor}楼-{self.name}"


# 3. 座位表
class Seat(models.Model):
    STATUS_CHOICES = [
        ('available', '可用'),
        ('occupied', '已占用'),
        ('maintenance', '维护中'),
    ]
    
    study_room = models.ForeignKey(StudyRoom, on_delete=models.CASCADE, related_name='seats', verbose_name='所属自习室')
    seat_number = models.CharField('座位号', max_length=20)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='available')
    has_power = models.BooleanField('是否有电源', default=True)
    has_lamp = models.BooleanField('是否有台灯', default=False)
    description = models.CharField('描述', max_length=200, blank=True, null=True)
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'seat'
        verbose_name = '座位'
        verbose_name_plural = verbose_name
        ordering = ['study_room', 'seat_number']
        unique_together = ['study_room', 'seat_number']
    
    def __str__(self):
        return f"{self.study_room.name}-{self.seat_number}"


# 4. 预约表
class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', '待签到'),
        ('confirmed', '已签到'),
        ('completed', '已完成'),
        ('cancelled', '已取消'),
        ('violated', '违规'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings', verbose_name='预约用户')
    seat = models.ForeignKey(Seat, on_delete=models.CASCADE, related_name='bookings', verbose_name='预约座位')
    booking_date = models.DateField('预约日期')
    start_time = models.TimeField('开始时间')
    end_time = models.TimeField('结束时间')
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='pending')
    check_in_time = models.DateTimeField('签到时间', blank=True, null=True)
    check_out_time = models.DateTimeField('签退时间', blank=True, null=True)
    temp_leave_count = models.IntegerField('临时离开次数', default=0)
    is_temp_leave = models.BooleanField('是否临时离开', default=False)
    temp_leave_time = models.DateTimeField('临时离开时间', blank=True, null=True)
    is_suspicious_checkin = models.BooleanField('是否可疑签到', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'booking'
        verbose_name = '预约记录'
        verbose_name_plural = verbose_name
        ordering = ['-booking_date', '-start_time']
    
    def __str__(self):
        return f"{self.user.username}-{self.seat}-{self.booking_date}"


# 5. 违规记录表
class ViolationRecord(models.Model):
    VIOLATION_TYPE_CHOICES = [
        ('no_show', '未签到'),
        ('late', '迟到'),
        ('early_leave', '早退'),
        ('temp_leave_timeout', '临时离开超时'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='violations', verbose_name='违规用户')
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='violations', verbose_name='相关预约', blank=True, null=True)
    violation_type = models.CharField('违规类型', max_length=20, choices=VIOLATION_TYPE_CHOICES)
    description = models.TextField('描述', blank=True, null=True)
    created_at = models.DateTimeField('违规时间', auto_now_add=True)
    
    class Meta:
        db_table = 'violation_record'
        verbose_name = '违规记录'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username}-{self.get_violation_type_display()}-{self.created_at}"


# 6. 系统配置表
class SystemConfig(models.Model):
    key = models.CharField('配置键', max_length=100, unique=True)
    value = models.CharField('配置值', max_length=500)
    description = models.CharField('描述', max_length=200, blank=True, null=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'system_config'
        verbose_name = '系统配置'
        verbose_name_plural = verbose_name
    
    def __str__(self):
        return f"{self.key}: {self.value}"


# 7. 通知表
class Notification(models.Model):
    TYPE_CHOICES = [
        ('booking_reminder', '预约提醒'),
        ('checkin_reminder', '签到提醒'),
        ('temp_leave_reminder', '临时离开提醒'),
        ('violation_notice', '违规通知'),
        ('cleanup_notice', '清理申请通知'),
        ('system_notice', '系统通知'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications', verbose_name='接收用户')
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='notifications', verbose_name='相关预约', blank=True, null=True)
    type = models.CharField('通知类型', max_length=30, choices=TYPE_CHOICES)
    title = models.CharField('标题', max_length=200)
    content = models.TextField('内容')
    is_read = models.BooleanField('是否已读', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'notification'
        verbose_name = '通知'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username}-{self.get_type_display()}-{self.created_at}"


# 8. 清理申请表
class CleanupRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', '待处理'),
        ('accepted', '已受理'),
        ('rejected', '已拒绝'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cleanup_requests', verbose_name='申请用户')
    seat = models.ForeignKey(Seat, on_delete=models.CASCADE, related_name='cleanup_requests', verbose_name='目标座位')
    reason = models.TextField('申请原因', blank=True, null=True)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='pending')
    handler = models.ForeignKey(User, on_delete=models.SET_NULL, related_name='handled_cleanup_requests', verbose_name='处理人', blank=True, null=True)
    handler_note = models.TextField('处理备注', blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    handled_at = models.DateTimeField('处理时间', blank=True, null=True)
    
    class Meta:
        db_table = 'cleanup_request'
        verbose_name = '清理申请'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username}-{self.seat}-{self.get_status_display()}"
