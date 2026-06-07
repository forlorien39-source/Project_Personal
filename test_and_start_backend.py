#!/usr/bin/env python
# -*- coding: utf-8 -*-
import os
import sys
import django

# 设置 Django 环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'study_room_backend.settings')
django.setup()

# 测试数据库连接
try:
    from django.db import connection
    connection.ensure_connection()
    print("✓ 数据库连接成功")
except Exception as e:
    print(f"✗ 数据库连接失败: {e}")
    sys.exit(1)

# 启动服务器
print("\n正在启动 Django 服务器...")
print("访问地址: http://localhost:8000/")
print("API 地址: http://localhost:8000/api/")
print("\n按 Ctrl+C 停止服务\n")

from django.core.management import execute_from_command_line
execute_from_command_line(['manage.py', 'runserver', '0.0.0.0:8000'])












