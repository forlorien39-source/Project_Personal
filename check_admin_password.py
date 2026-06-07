"""
检查管理员密码
"""
import os
import django
import hashlib

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'study_room_backend.settings')
django.setup()

from api.models import User

admin = User.objects.get(username='admin')
print(f"管理员用户名: {admin.username}")
print(f"管理员密码(MD5): {admin.password}")
print(f"\nadmin123 的 MD5: {hashlib.md5('admin123'.encode()).hexdigest()}")

# 重置密码为 admin123
admin.password = hashlib.md5('admin123'.encode()).hexdigest()
admin.save()
print(f"\n✓ 已重置管理员密码为: admin123")
