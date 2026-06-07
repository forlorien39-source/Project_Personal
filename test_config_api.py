"""
测试系统配置API
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'study_room_backend.settings')
django.setup()

from api.models import SystemConfig, User

# 1. 检查系统配置数据
print("=" * 50)
print("检查系统配置数据:")
print("=" * 50)
configs = SystemConfig.objects.all()
print(f"共有 {configs.count()} 个配置项:\n")
for config in configs:
    print(f"  {config.key}: {config.value} ({config.description})")

# 2. 检查管理员账号
print("\n" + "=" * 50)
print("检查管理员账号:")
print("=" * 50)
admins = User.objects.filter(role='admin')
print(f"共有 {admins.count()} 个管理员账号:\n")
for admin in admins:
    print(f"  用户名: {admin.username}, 姓名: {admin.name}")

print("\n" + "=" * 50)
