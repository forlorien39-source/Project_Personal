from __future__ import absolute_import, unicode_literals
import os
from celery import Celery
from celery.schedules import crontab

# 设置默认Django设置模块
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'study_room_backend.settings')

app = Celery('study_room_backend')

# 使用字符串，以便worker不必序列化配置对象
app.config_from_object('django.conf:settings', namespace='CELERY')

# 从所有已注册的Django应用配置加载任务模块
app.autodiscover_tasks()

# 配置周期性任务
app.conf.beat_schedule = {
    'restore-credit-score-daily': {
        'task': 'api.tasks.restore_credit_score',
        'schedule': crontab(hour=0, minute=0),  # 每天午夜执行
    },
    'check-timeout-bookings': {
        'task': 'api.tasks.check_timeout_bookings',
        'schedule': crontab(minute='*/5'),  # 每5分钟执行一次
    },
    'send-timeout-reminders': {
        'task': 'api.tasks.send_timeout_reminders',
        'schedule': crontab(minute='*/2'),  # 每2分钟执行一次
    },
}
app.conf.timezone = 'Asia/Shanghai'
