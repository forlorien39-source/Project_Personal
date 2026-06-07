from django.contrib import admin
from .models import User, StudyRoom, Seat, Booking, ViolationRecord, SystemConfig


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['username', 'name', 'role', 'violation_count', 'is_banned', 'created_at']
    list_filter = ['role', 'is_banned']
    search_fields = ['username', 'name']


@admin.register(StudyRoom)
class StudyRoomAdmin(admin.ModelAdmin):
    list_display = ['name', 'building', 'floor', 'total_seats', 'available_seats', 'is_active']
    list_filter = ['building', 'floor', 'is_active']
    search_fields = ['name', 'building']


@admin.register(Seat)
class SeatAdmin(admin.ModelAdmin):
    list_display = ['study_room', 'seat_number', 'status', 'has_power', 'has_lamp', 'is_active']
    list_filter = ['status', 'has_power', 'has_lamp', 'is_active']
    search_fields = ['seat_number']


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['user', 'seat', 'booking_date', 'start_time', 'end_time', 'status']
    list_filter = ['status', 'booking_date']
    search_fields = ['user__username', 'seat__seat_number']


@admin.register(ViolationRecord)
class ViolationRecordAdmin(admin.ModelAdmin):
    list_display = ['user', 'violation_type', 'created_at']
    list_filter = ['violation_type', 'created_at']
    search_fields = ['user__username']


@admin.register(SystemConfig)
class SystemConfigAdmin(admin.ModelAdmin):
    list_display = ['key', 'value', 'description', 'updated_at']
    search_fields = ['key', 'description']
