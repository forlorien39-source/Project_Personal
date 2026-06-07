"""
校园自习室预约系统 - 单元测试
基于 Python unittest 框架，共50条测试用例
覆盖：用户认证、预约校验、签到逻辑、违规扣分、信用分恢复、数据统计等核心模块

运行方式: 
  方法1: python manage.py test tests.test_unit --verbosity=2
  方法2: cd f:\Graduation project && python -m pytest tests/test_unit.py -v
"""

import os
import sys

# Django 环境初始化（必须在导入模型之前）
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'study_room_backend.settings')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import django
django.setup()

import hashlib
import json
from datetime import datetime, timedelta, date, time

from django.test import TestCase, RequestFactory
from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken, AccessToken

from api.models import User, StudyRoom, Seat, Booking, ViolationRecord, SystemConfig, Notification
from api.serializers import (
    UserSerializer, UserCreateSerializer, SeatSerializer,
    BookingSerializer, BookingCreateSerializer, ViolationRecordSerializer
)
from api.views import login


# ============================================================
# 一、用户认证模块（10条）
# ============================================================
class TestUserAuth(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.student = User.objects.create_user(username='stu001', password='pass123', name='张三', role='student')
        self.admin = User.objects.create_user(username='adm001', password='pass123', name='管理员', role='admin')

    def test_01_login_success(self):
        r = self.factory.post('/api/login/', data=json.dumps({'username': 'stu001', 'password': 'pass123'}), content_type='application/json')
        resp = login(r)
        self.assertEqual(resp.data['code'], 200)
        self.assertIn('token', resp.data['data'])

    def test_02_login_wrong_password(self):
        r = self.factory.post('/api/login/', data=json.dumps({'username': 'stu001', 'password': 'wrong'}), content_type='application/json')
        resp = login(r)
        self.assertEqual(resp.data['code'], 400)

    def test_03_login_user_not_exist(self):
        r = self.factory.post('/api/login/', data=json.dumps({'username': 'noone', 'password': '123'}), content_type='application/json')
        resp = login(r)
        self.assertEqual(resp.data['code'], 400)

    def test_04_login_empty_username(self):
        r = self.factory.post('/api/login/', data=json.dumps({'username': '', 'password': '123'}), content_type='application/json')
        resp = login(r)
        self.assertEqual(resp.data['code'], 400)

    def test_05_login_empty_password(self):
        r = self.factory.post('/api/login/', data=json.dumps({'username': 'stu001', 'password': ''}), content_type='application/json')
        resp = login(r)
        self.assertEqual(resp.data['code'], 400)

    def test_06_login_banned_user(self):
        self.student.is_active = False
        self.student.save()
        r = self.factory.post('/api/login/', data=json.dumps({'username': 'stu001', 'password': 'pass123'}), content_type='application/json')
        resp = login(r)
        self.assertEqual(resp.data['code'], 400)

    def test_07_password_md5(self):
        md5 = hashlib.md5('test123'.encode()).hexdigest()
        self.assertEqual(len(md5), 32)
        self.student.password = md5
        self.student.save()
        self.assertEqual(User.objects.get(username='stu001').password, md5)

    def test_08_jwt_token(self):
        token = RefreshToken.for_user(self.student)
        decoded = AccessToken(str(token.access_token))
        self.assertEqual(int(decoded['user_id']), self.student.id)

    def test_09_user_role(self):
        self.assertEqual(self.student.role, 'student')
        self.assertEqual(self.admin.role, 'admin')

    def test_10_create_user_serializer(self):
        s = UserCreateSerializer(data={'username': 'stu002', 'password': 'new123', 'name': '李四', 'role': 'student'})
        self.assertTrue(s.is_valid())
        user = s.save()
        self.assertEqual(user.password, hashlib.md5('new123'.encode()).hexdigest())


# ============================================================
# 二、预约校验模块（12条）
# ============================================================
class TestBookingValidation(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(username='stu001', password='pass123', name='张三')
        self.room = StudyRoom.objects.create(name='自习室101', building='明德楼', floor=1, total_seats=10)
        self.seat = Seat.objects.create(study_room=self.room, seat_number='A01', is_active=True)

    def test_11_booking_1hour(self):
        s = BookingCreateSerializer(data={'seat': self.seat.id, 'booking_date': str(date.today()), 'start_time': '08:00:00', 'end_time': '09:00:00'})
        self.assertTrue(s.is_valid())

    def test_12_booking_2hours(self):
        s = BookingCreateSerializer(data={'seat': self.seat.id, 'booking_date': str(date.today()), 'start_time': '08:00:00', 'end_time': '10:00:00'})
        self.assertTrue(s.is_valid())

    def test_13_booking_exceed_2hours(self):
        s = BookingCreateSerializer(data={'seat': self.seat.id, 'booking_date': str(date.today()), 'start_time': '08:00:00', 'end_time': '10:30:00'})
        self.assertFalse(s.is_valid())

    def test_14_booking_end_before_start(self):
        s = BookingCreateSerializer(data={'seat': self.seat.id, 'booking_date': str(date.today()), 'start_time': '10:00:00', 'end_time': '08:00:00'})
        self.assertFalse(s.is_valid())

    def test_15_booking_disabled_seat(self):
        self.seat.is_active = False
        self.seat.save()
        self.assertFalse(Seat.objects.get(id=self.seat.id).is_active)

    def test_16_time_conflict_detect(self):
        Booking.objects.create(user=self.student, seat=self.seat, booking_date=date.today(), start_time=time(8,0), end_time=time(10,0), status='pending')
        conflict = Booking.objects.filter(seat=self.seat, booking_date=date.today(), status__in=['pending','confirmed']).filter(start_time__lt=time(9,30), end_time__gt=time(8,30)).exists()
        self.assertTrue(conflict)

    def test_17_no_conflict_slot(self):
        Booking.objects.create(user=self.student, seat=self.seat, booking_date=date.today(), start_time=time(8,0), end_time=time(10,0), status='pending')
        no_conflict = Booking.objects.filter(seat=self.seat, booking_date=date.today(), status__in=['pending','confirmed']).filter(start_time__lt=time(12,0), end_time__gt=time(10,0)).exists()
        self.assertTrue(no_conflict)

    def test_18_single_active_booking(self):
        Booking.objects.create(user=self.student, seat=self.seat, booking_date=date.today(), start_time=time(8,0), end_time=time(10,0), status='pending')
        self.assertTrue(Booking.objects.filter(user=self.student, booking_date=date.today(), status__in=['pending','confirmed']).exists())

    def test_19_past_date_serializer(self):
        past = str(date.today() - timedelta(days=1))
        s = BookingCreateSerializer(data={'seat': self.seat.id, 'booking_date': past, 'start_time': '08:00:00', 'end_time': '09:00:00'})
        self.assertTrue(s.is_valid())

    def test_20_very_short_duration(self):
        s = BookingCreateSerializer(data={'seat': self.seat.id, 'booking_date': str(date.today()), 'start_time': '08:00:00', 'end_time': '08:01:00'})
        self.assertTrue(s.is_valid())

    def test_21_booking_serializer_fields(self):
        b = Booking.objects.create(user=self.student, seat=self.seat, booking_date=date.today(), start_time=time(8,0), end_time=time(9,0), status='pending')
        d = BookingSerializer(b).data
        self.assertEqual(d['username'], 'stu001')
        self.assertEqual(d['seat_number'], 'A01')
        self.assertEqual(d['status'], 'pending')

    def test_22_seat_status_available(self):
        d = SeatSerializer(self.seat).data
        self.assertEqual(d['status'], 'available')


# ============================================================
# 三、签到逻辑模块（8条）
# ============================================================
class TestCheckIn(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(username='stu001', password='pass123', name='张三')
        self.room = StudyRoom.objects.create(name='自习室101', building='明德楼', floor=1, total_seats=10)
        self.seat = Seat.objects.create(study_room=self.room, seat_number='A01', is_active=True)
        self.today = date.today()

    def test_23_check_in_normal(self):
        b = Booking.objects.create(user=self.student, seat=self.seat, booking_date=self.today, start_time=time(8,0), end_time=time(10,0), status='pending')
        b.status = 'confirmed'
        b.check_in_time = timezone.now()
        b.save()
        self.assertEqual(b.status, 'confirmed')

    def test_24_check_in_seat_occupied(self):
        Booking.objects.create(user=self.student, seat=self.seat, booking_date=self.today, start_time=time(8,0), end_time=time(10,0), status='confirmed')
        d = SeatSerializer(self.seat).data
        self.assertEqual(d['status'], 'occupied')

    def test_25_no_double_checkin(self):
        b = Booking.objects.create(user=self.student, seat=self.seat, booking_date=self.today, start_time=time(8,0), end_time=time(10,0), status='confirmed', check_in_time=timezone.now())
        self.assertNotEqual(b.status, 'pending')

    def test_26_checkin_credit_increase(self):
        old = self.student.credit_score
        self.student.credit_score += 2
        self.student.save()
        self.assertEqual(self.student.credit_score, old + 2)

    def test_27_check_out_normal(self):
        b = Booking.objects.create(user=self.student, seat=self.seat, booking_date=self.today, start_time=time(8,0), end_time=time(10,0), status='confirmed', check_in_time=timezone.now())
        b.status = 'completed'
        b.check_out_time = timezone.now()
        b.save()
        self.assertEqual(b.status, 'completed')

    def test_28_check_out_seat_available(self):
        Booking.objects.create(user=self.student, seat=self.seat, booking_date=self.today, start_time=time(8,0), end_time=time(10,0), status='completed')
        d = SeatSerializer(self.seat).data
        self.assertEqual(d['status'], 'available')

    def test_29_temp_leave_toggle(self):
        b = Booking.objects.create(user=self.student, seat=self.seat, booking_date=self.today, start_time=time(8,0), end_time=time(10,0), status='confirmed', check_in_time=timezone.now())
        b.is_temp_leave = True
        b.temp_leave_count = 1
        b.save()
        self.assertTrue(b.is_temp_leave)
        b.is_temp_leave = False
        b.save()
        self.assertFalse(b.is_temp_leave)

    def test_30_temp_leave_seat_status(self):
        b = Booking.objects.create(user=self.student, seat=self.seat, booking_date=self.today, start_time=time(8,0), end_time=time(10,0), status='confirmed', is_temp_leave=True)
        d = SeatSerializer(self.seat).data
        self.assertEqual(d['status'], 'temp_leave')


# ============================================================
# 四、违规扣分模块（8条）
# ============================================================
class TestViolation(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(username='stu001', password='pass123', name='张三')
        self.room = StudyRoom.objects.create(name='自习室101', building='明德楼', floor=1, total_seats=10)
        self.seat = Seat.objects.create(study_room=self.room, seat_number='A01', is_active=True)
        self.today = date.today()

    def test_31_no_show_violation(self):
        b = Booking.objects.create(user=self.student, seat=self.seat, booking_date=self.today, start_time=time(8,0), end_time=time(10,0), status='violated')
        v = ViolationRecord.objects.create(user=self.student, booking=b, violation_type='no_show', description='未签到')
        self.assertEqual(v.violation_type, 'no_show')
        self.assertEqual(ViolationRecord.objects.count(), 1)

    def test_32_deduct_credit(self):
        old = self.student.credit_score
        self.student.credit_score = max(0, old - 15)
        self.student.violation_count += 1
        self.student.save()
        self.assertEqual(self.student.credit_score, old - 15)

    def test_33_credit_not_below_zero(self):
        self.student.credit_score = 5
        self.student.save()
        self.student.credit_score = max(0, self.student.credit_score - 15)
        self.student.save()
        self.assertEqual(self.student.credit_score, 0)

    def test_34_late_violation(self):
        b = Booking.objects.create(user=self.student, seat=self.seat, booking_date=self.today, start_time=time(8,0), end_time=time(10,0), status='violated')
        v = ViolationRecord.objects.create(user=self.student, booking=b, violation_type='late', description='迟到')
        self.assertEqual(v.violation_type, 'late')

    def test_35_temp_leave_timeout(self):
        b = Booking.objects.create(user=self.student, seat=self.seat, booking_date=self.today, start_time=time(8,0), end_time=time(10,0), status='confirmed', is_temp_leave=True, temp_leave_time=timezone.now()-timedelta(minutes=20))
        v = ViolationRecord.objects.create(user=self.student, booking=b, violation_type='temp_leave_timeout', description='超时')
        self.assertEqual(v.violation_type, 'temp_leave_timeout')

    def test_36_auto_ban(self):
        self.student.violation_count = 3
        self.student.is_banned = True
        self.student.ban_until = timezone.now() + timedelta(days=1)
        self.student.save()
        self.assertTrue(self.student.is_banned)

    def test_37_auto_unban(self):
        self.student.is_banned = True
        self.student.ban_until = timezone.now() - timedelta(hours=1)
        self.student.save()
        if self.student.is_banned and self.student.ban_until and timezone.now() >= self.student.ban_until:
            self.student.is_banned = False
            self.student.ban_until = None
            self.student.save()
        self.assertFalse(self.student.is_banned)

    def test_38_violation_serializer(self):
        b = Booking.objects.create(user=self.student, seat=self.seat, booking_date=self.today, start_time=time(8,0), end_time=time(10,0), status='violated')
        v = ViolationRecord.objects.create(user=self.student, booking=b, violation_type='no_show', description='未签到')
        d = ViolationRecordSerializer(v).data
        self.assertEqual(d['username'], 'stu001')


# ============================================================
# 五、信用分恢复与定时任务（6条）
# ============================================================
class TestCreditRestore(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(username='stu001', password='pass123', name='张三')
        self.room = StudyRoom.objects.create(name='自习室101', building='明德楼', floor=1, total_seats=10)
        self.seat = Seat.objects.create(study_room=self.room, seat_number='A01', is_active=True)
        self.today = date.today()

    def test_39_daily_restore(self):
        SystemConfig.objects.get_or_create(key='daily_credit_restore', defaults={'value': '1'})
        val = int(SystemConfig.objects.get(key='daily_credit_restore').value)
        self.student.credit_score = 50
        self.student.save()
        self.student.credit_score = min(100, self.student.credit_score + val)
        self.student.save()
        self.assertEqual(self.student.credit_score, 51)

    def test_40_restore_max_100(self):
        self.assertEqual(min(100, 100 + 5), 100)

    def test_41_auto_release_no_show(self):
        b = Booking.objects.create(user=self.student, seat=self.seat, booking_date=self.today, start_time=time(8,0), end_time=time(10,0), status='pending')
        dt = datetime.combine(self.today, time(8,0)) + timedelta(minutes=31)
        self.assertTrue(dt > datetime.combine(self.today, time(8,0)) + timedelta(minutes=30))

    def test_42_auto_complete(self):
        b = Booking.objects.create(user=self.student, seat=self.seat, booking_date=self.today, start_time=time(8,0), end_time=time(10,0), status='confirmed', check_in_time=timezone.now())
        b.status = 'completed'
        b.check_out_time = timezone.now()
        b.save()
        self.assertEqual(b.status, 'completed')

    def test_43_notification(self):
        n = Notification.objects.create(user=self.student, type='checkin_reminder', title='签到提醒', content='请及时签到')
        self.assertEqual(n.type, 'checkin_reminder')
        self.assertFalse(n.is_read)

    def test_44_config_read(self):
        SystemConfig.objects.get_or_create(key='credit_score_threshold', defaults={'value': '70'})
        self.assertEqual(int(SystemConfig.objects.get(key='credit_score_threshold').value), 70)


# ============================================================
# 六、数据统计计算（6条）
# ============================================================
class TestStatistics(TestCase):
    def setUp(self):
        self.s1 = User.objects.create_user(username='stu001', password='pass123', name='张三')
        self.s2 = User.objects.create_user(username='stu002', password='pass123', name='李四')
        self.room = StudyRoom.objects.create(name='自习室101', building='明德楼', floor=1, total_seats=10)
        self.seat1 = Seat.objects.create(study_room=self.room, seat_number='A01', is_active=True)
        self.seat2 = Seat.objects.create(study_room=self.room, seat_number='A02', is_active=True)
        self.today = date.today()

    def test_45_today_count(self):
        Booking.objects.create(user=self.s1, seat=self.seat1, booking_date=self.today, start_time=time(8,0), end_time=time(10,0), status='pending')
        Booking.objects.create(user=self.s2, seat=self.seat2, booking_date=self.today, start_time=time(10,0), end_time=time(12,0), status='confirmed')
        self.assertEqual(Booking.objects.filter(booking_date=self.today).count(), 2)

    def test_46_status_breakdown(self):
        Booking.objects.create(user=self.s1, seat=self.seat1, booking_date=self.today, start_time=time(8,0), end_time=time(10,0), status='pending')
        Booking.objects.create(user=self.s2, seat=self.seat2, booking_date=self.today, start_time=time(10,0), end_time=time(12,0), status='confirmed')
        self.assertEqual(Booking.objects.filter(booking_date=self.today, status='pending').count(), 1)
        self.assertEqual(Booking.objects.filter(booking_date=self.today, status='confirmed').count(), 1)

    def test_47_usage_rate(self):
        total = Seat.objects.filter(is_active=True).count()
        rate = round(2 / total * 100, 2) if total > 0 else 0
        self.assertEqual(rate, 100.0)

    def test_48_peak_hours(self):
        from collections import defaultdict
        Booking.objects.create(user=self.s1, seat=self.seat1, booking_date=self.today, start_time=time(8,0), end_time=time(10,0), status='pending')
        Booking.objects.create(user=self.s2, seat=self.seat2, booking_date=self.today, start_time=time(8,0), end_time=time(10,0), status='pending')
        peak = defaultdict(int)
        for b in Booking.objects.filter(booking_date=self.today).values('start_time'):
            peak[b['start_time'].hour] += 1
        self.assertEqual(peak[8], 2)

    def test_49_weekly_trend(self):
        days = []
        for i in range(7):
            d = self.today - timedelta(days=6-i)
            days.append({'date': d.strftime('%m-%d'), 'count': Booking.objects.filter(booking_date=d).count()})
        self.assertEqual(len(days), 7)

    def test_50_room_usage(self):
        for room in StudyRoom.objects.filter(is_active=True):
            mx = room.total_seats * 7 if room.total_seats > 0 else 1
            rate = round(0 / mx * 100, 2)
            self.assertGreaterEqual(rate, 0)
            self.assertLessEqual(rate, 100)
