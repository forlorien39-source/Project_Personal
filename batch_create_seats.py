import os
import sys
import django

# 添加项目路径
sys.path.insert(0, r'f:\Graduation project')
os.chdir(r'f:\Graduation project')

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'study_room_backend.settings')
django.setup()

from api.models import StudyRoom, Seat
from datetime import datetime

# 获取所有需要生成座位的自习室（排除id=1，已经生成）
rooms = StudyRoom.objects.filter(id__gt=1).order_by('id')

for room in rooms:
    print(f'正在为 {room.name} 生成 {room.total_seats} 个座位...')
    
    seats_to_create = []
    for i in range(1, room.total_seats + 1):
        seat = Seat(
            seat_number=f'{i:02d}座',
            status='available',
            has_power=(i % 2 == 1),  # 奇数座位有插座
            has_lamp=(i % 3 == 0),   # 每3个座位有台灯
            is_active=True,
            study_room=room
        )
        seats_to_create.append(seat)
    
    # 批量创建
    Seat.objects.bulk_create(seats_to_create)
    print(f'完成！已为 {room.name} 生成 {len(seats_to_create)} 个座位')

print('\n所有座位生成完成！')
print(f'总座位数: {Seat.objects.count()}')
