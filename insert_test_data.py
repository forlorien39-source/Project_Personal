import mysql.connector
from datetime import datetime

try:
    # 连接数据库
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='123456',
        database='study_room_db'
    )
    cursor = conn.cursor()
    
    print("✓ 数据库连接成功")
    
    # 删除旧的测试数据
    cursor.execute("DELETE FROM user WHERE username IN ('admin', '20210001', '20210002', '20210003')")
    
    # 插入管理员账号 (密码: admin123 的 MD5)
    cursor.execute("""
        INSERT INTO user (username, password, name, role, is_staff, is_superuser, is_active, violation_count, is_banned, created_at)
        VALUES ('admin', '0192023a7bbd73250516f069df18b500', '系统管理员', 'admin', 1, 1, 1, 0, 0, NOW())
    """)
    print("✓ 管理员账号创建成功: admin / admin123")
    
    # 插入学生账号 (密码: 123456 的 MD5)
    students = [
        ('20210001', '张三'),
        ('20210002', '李四'),
        ('20210003', '王五')
    ]
    
    for username, name in students:
        cursor.execute("""
            INSERT INTO user (username, password, name, role, is_staff, is_superuser, is_active, violation_count, is_banned, created_at)
            VALUES (%s, 'e10adc3949ba59abbe56e057f20f883e', %s, 'student', 0, 0, 1, 0, 0, NOW())
        """, (username, name))
    print(f"✓ 学生账号创建成功: 20210001 / 123456")
    
    # 插入系统配置
    cursor.execute("DELETE FROM system_config")
    configs = [
        ('max_booking_hours', '2', '单次最长预约时长（小时）'),
        ('violation_threshold', '3', '违规阈值（次）'),
        ('ban_duration_days', '1', '禁用时长（天）')
    ]
    for key, value, desc in configs:
        cursor.execute("""
            INSERT INTO system_config (`key`, `value`, description, updated_at)
            VALUES (%s, %s, %s, NOW())
        """, (key, value, desc))
    print("✓ 系统配置插入成功")
    
    # 插入自习室数据
    cursor.execute("DELETE FROM study_room")
    rooms = [
        ('第一自习室', 'A栋', 1, '安静的学习环境'),
        ('第二自习室', 'A栋', 2, '宽敞明亮'),
        ('第三自习室', 'B栋', 1, '配备空调'),
        ('第四自习室', 'B栋', 2, '临窗位置多')
    ]
    for name, building, floor, desc in rooms:
        cursor.execute("""
            INSERT INTO study_room (name, building, floor, total_seats, available_seats, description, is_active, created_at, updated_at)
            VALUES (%s, %s, %s, 20, 20, %s, 1, NOW(), NOW())
        """, (name, building, floor, desc))
    print("✓ 自习室数据插入成功")
    
    # 提交事务
    conn.commit()
    
    print("\n" + "="*50)
    print("✓ 所有测试数据插入成功！")
    print("="*50)
    print("\n测试账号：")
    print("  管理员: admin / admin123")
    print("  学生: 20210001 / 123456")
    print("\n后端地址: http://localhost:8000/")
    print("管理后台: http://localhost:8000/admin/")
    
    cursor.close()
    conn.close()
    
except mysql.connector.Error as e:
    print(f"❌ 数据库操作失败: {e}")
except Exception as e:
    print(f"❌ 发生错误: {e}")
