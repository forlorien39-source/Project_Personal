"""
初始化系统配置数据
运行命令: python init_system_config.py
"""
import os
import django

# 设置 Django 环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'study_room_backend.settings')
django.setup()

from api.models import SystemConfig

# 系统配置初始数据
config_data = [
    {
        'key': 'credit_score_threshold',
        'value': '70',
        'description': '信用分预约门槛，低于此值无法预约'
    },
    {
        'key': 'no_show_penalty_0_10',
        'value': '3',
        'description': '预约开始后10-20分钟签到扣除的信用分'
    },
    {
        'key': 'no_show_penalty_10_30',
        'value': '5',
        'description': '预约开始后20-30分钟签到扣除的信用分'
    },
    {
        'key': 'no_show_penalty_30_plus',
        'value': '15',
        'description': '预约开始后30分钟以上未签到扣除的信用分'
    },
    {
        'key': 'temp_leave_duration',
        'value': '15',
        'description': '临时离开允许的时长（分钟）'
    },
    {
        'key': 'temp_leave_limit',
        'value': '1',
        'description': '单次预约允许的临时离开次数'
    },
    {
        'key': 'temp_leave_penalty',
        'value': '10',
        'description': '临时离开超时扣除的信用分'
    },
    {
        'key': 'violation_threshold',
        'value': '3',
        'description': '违规次数达到此值将被封禁'
    }
]

def init_system_config():
    """初始化系统配置"""
    created_count = 0
    updated_count = 0
    
    for config in config_data:
        obj, created = SystemConfig.objects.update_or_create(
            key=config['key'],
            defaults={
                'value': config['value'],
                'description': config['description']
            }
        )
        
        if created:
            created_count += 1
            print(f"✓ 创建配置: {config['key']} = {config['value']}")
        else:
            updated_count += 1
            print(f"✓ 更新配置: {config['key']} = {config['value']}")
    
    print(f"\n初始化完成！共创建 {created_count} 个配置，更新 {updated_count} 个配置。")

if __name__ == '__main__':
    print("开始初始化系统配置...")
    print("-" * 50)
    init_system_config()
    print("-" * 50)
