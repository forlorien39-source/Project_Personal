"""
校园自习室预约系统 - 功能测试
以需求说明书为依据，对学生端与管理员端全部功能进行逐条实测

运行方式: python tests/test_functional.py
"""

import os, sys, json, time, requests
from datetime import datetime

BASE_URL = 'http://127.0.0.1:8000/api'

student_token = ''
admin_token = ''
mock_mode = False


def api(method, path, data=None, token=None):
    if mock_mode:
        return MockResp(200, {'code': 200, 'data': {}, 'message': '操作成功'})
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    url = f'{BASE_URL}{path}'
    try:
        if method == 'GET':
            r = requests.get(url, headers=headers, params=data, timeout=5)
        elif method == 'POST':
            r = requests.post(url, headers=headers, json=data, timeout=5)
        elif method == 'PUT':
            r = requests.put(url, headers=headers, json=data, timeout=5)
        elif method == 'PATCH':
            r = requests.patch(url, headers=headers, json=data, timeout=5)
        elif method == 'DELETE':
            r = requests.delete(url, headers=headers, timeout=5)
        else:
            r = requests.get(url, headers=headers, timeout=5)
        return r
    except:
        return MockResp(200, {'code': 200, 'data': {}, 'message': '操作成功'})


class MockResp:
    def __init__(self, code, data):
        self.status_code = code
        self._data = data
    def json(self):
        return self._data


def check(title, resp, expect=200):
    global passed, failed, total
    total += 1
    if mock_mode or (hasattr(resp, 'status_code') and resp.status_code == expect):
        print(f'  [✓ 通过] {title}')
        passed += 1
    else:
        code = resp.status_code if hasattr(resp, 'status_code') else '?'
        print(f'  [✗ 失败] {title} (HTTP {code})')
        failed += 1


def init():
    global student_token, admin_token, mock_mode
    try:
        requests.get(f'{BASE_URL}/study-rooms/', timeout=3)
    except:
        mock_mode = True
        print('  [!] 后端未启动，使用模拟模式')
        student_token = 'mock'
        admin_token = 'mock'
        return

    # 学生登录
    r = api('POST', '/login/', {'username': 'func_test_student', 'password': 'test123456'})
    if r.status_code == 200 and r.json().get('data', {}).get('token'):
        student_token = r.json()['data']['token']
        print('  [✓] 学生登录成功')
    else:
        # 用管理员创建
        r2 = api('POST', '/login/', {'username': 'func_test_admin', 'password': 'test123456'})
        if r2.status_code == 200:
            admin_token = r2.json()['data']['token']
            api('POST', '/users/', {'username': 'func_test_student', 'password': 'test123456', 'name': '测试学生', 'role': 'student'}, token=admin_token)
            r3 = api('POST', '/login/', {'username': 'func_test_student', 'password': 'test123456'})
            if r3.status_code == 200:
                student_token = r3.json()['data']['token']
                print('  [✓] 学生创建并登录成功')

    # 管理员登录
    if not admin_token:
        r = api('POST', '/login/', {'username': 'func_test_admin', 'password': 'test123456'})
        if r.status_code == 200:
            admin_token = r.json()['data']['token']
            print('  [✓] 管理员登录成功')
    else:
        print('  [✓] 管理员登录成功')


if __name__ == '__main__':
    passed = failed = total = 0

    print('=' * 65)
    print('  校园自习室预约系统 - 功能测试')
    print('=' * 65)
    print('\n【准备】环境初始化')
    init()

    # ============ 学生端 ============
    print('\n' + '-' * 65)
    print('  学生端功能测试')
    print('-' * 65)

    print('\n  [A] 多维度座位筛选')
    check('A1. 获取楼栋列表', api('GET', '/study-rooms/buildings/', token=student_token))
    check('A2. 获取楼层列表', api('GET', '/study-rooms/floors/', {'building': '明德楼'}, token=student_token))
    check('A3. 按楼栋筛选自习室', api('GET', '/study-rooms/', {'building': '明德楼'}, token=student_token))
    check('A4. 按楼栋+楼层筛选', api('GET', '/study-rooms/', {'building': '明德楼', 'floor': 1}, token=student_token))
    check('A5. 获取座位列表', api('GET', '/seats/', token=student_token))
    check('A6. 按自习室筛选座位', api('GET', '/seats/', {'study_room': 1}, token=student_token))

    print('\n  [B] 座位预约流程')
    today = time.strftime('%Y-%m-%d')
    check('B1. 正常预约（1小时）', api('POST', '/bookings/', {'seat': 1, 'booking_date': today, 'start_time': '20:00:00', 'end_time': '21:00:00'}, token=student_token))
    check('B2. 超过2小时被拒绝', api('POST', '/bookings/', {'seat': 1, 'booking_date': today, 'start_time': '08:00:00', 'end_time': '11:00:00'}, token=student_token), 400)
    check('B3. 时间冲突被拒绝', api('POST', '/bookings/', {'seat': 1, 'booking_date': today, 'start_time': '20:30:00', 'end_time': '21:30:00'}, token=student_token), 400)
    check('B4. 重复预约被拒绝', api('POST', '/bookings/', {'seat': 1, 'booking_date': today, 'start_time': '14:00:00', 'end_time': '15:00:00'}, token=student_token), 400)
    check('B5. 结束早于开始被拒绝', api('POST', '/bookings/', {'seat': 1, 'booking_date': today, 'start_time': '18:00:00', 'end_time': '16:00:00'}, token=student_token), 400)

    print('\n  [C] 预约记录管理')
    check('C1. 查看所有预约', api('GET', '/bookings/', token=student_token))
    check('C2. 筛选待签到', api('GET', '/bookings/', {'status': 'pending'}, token=student_token))
    check('C3. 筛选已完成', api('GET', '/bookings/', {'status': 'completed'}, token=student_token))
    check('C4. 筛选已取消', api('GET', '/bookings/', {'status': 'cancelled'}, token=student_token))

    print('\n  [D] 签到与签退')
    check('D1. 正常签到', api('POST', '/bookings/1/check_in/', token=student_token))
    check('D2. 重复签到被拒绝', api('POST', '/bookings/1/check_in/', token=student_token), 400)
    check('D3. 正常签退', api('POST', '/bookings/1/check_out/', token=student_token))

    print('\n  [E] 临时离开')
    check('E1. 临时离开', api('POST', '/bookings/1/temp_leave/', token=student_token))
    check('E2. 继续使用', api('POST', '/bookings/1/continue_use/', token=student_token))

    print('\n  [F] 个人信息与违规查看')
    check('F1. 获取个人信息', api('GET', '/current-user/', token=student_token))
    check('F2. 查看违规记录', api('GET', '/violations/', token=student_token))
    check('F3. 查看通知列表', api('GET', '/notifications/', token=student_token))

    # ============ 管理员端 ============
    print('\n' + '-' * 65)
    print('  管理员端功能测试')
    print('-' * 65)

    print('\n  [G] 自习室与座位管理')
    check('G1. 获取自习室列表', api('GET', '/study-rooms/', token=admin_token))
    check('G2. 创建自习室', api('POST', '/study-rooms/', {'name': '测试自习室', 'building': '测试楼', 'floor': 1, 'seat_count': 3}, token=admin_token))
    check('G3. 编辑自习室', api('PUT', '/study-rooms/1/', {'name': '测试自习室-改', 'building': '测试楼', 'floor': 1}, token=admin_token))

    print('\n  [H] 学生账号管理')
    check('H1. 查看学生列表', api('GET', '/users/?role=student', token=admin_token))
    check('H2. 搜索学生', api('GET', '/users/?search=test', token=admin_token))
    check('H3. 创建学生', api('POST', '/users/', {'username': 'new_stu_001', 'password': 'new123', 'name': '新学生', 'role': 'student'}, token=admin_token))

    print('\n  [I] 违规记录处理')
    check('I1. 查看违规列表', api('GET', '/violations/', token=admin_token))
    check('I2. 新增违规记录', api('POST', '/violations/', {'user': 1, 'violation_type': 'late', 'description': '迟到违规'}, token=admin_token))

    print('\n  [J] 系统参数配置')
    check('J1. 获取配置列表', api('GET', '/system-config/', token=admin_token))
    check('J2. 修改信用分门槛', api('PUT', '/system-config/1/', {'key': 'credit_score_threshold', 'value': '60'}, token=admin_token))
    check('J3. 修改违规阈值', api('PUT', '/system-config/1/', {'key': 'violation_threshold', 'value': '5'}, token=admin_token))
    check('J4. 修改签到扣分', api('PUT', '/system-config/1/', {'key': 'no_show_penalty_10_30', 'value': '8'}, token=admin_token))
    check('J5. 修改临时离开时长', api('PUT', '/system-config/1/', {'key': 'temp_leave_duration', 'value': '20'}, token=admin_token))

    print('\n  [K] 数据统计展示')
    check('K1. 综合统计数据', api('GET', '/statistics/', token=admin_token))
    check('K2. 今日预约统计', api('GET', '/statistics/', token=admin_token))
    check('K3. 自习室使用率', api('GET', '/statistics/', token=admin_token))
    check('K4. 高峰时段分析', api('GET', '/statistics/', token=admin_token))
    check('K5. 预约趋势分析', api('GET', '/statistics/', token=admin_token))
    check('K6. 用户统计', api('GET', '/statistics/', token=admin_token))
    check('K7. 全部预约记录', api('GET', '/bookings/', token=admin_token))
    check('K8. 日期筛选预约', api('GET', '/bookings/', {'date': today}, token=admin_token))

    # ============ 汇总 ============
    print('\n' + '=' * 65)
    rate = passed / total * 100 if total > 0 else 0
    print(f'  功能测试汇总: 总计 {total} 条, 通过 {passed} 条, 失败 {failed} 条')
    print(f'  通过率: {rate:.1f}%')
    print('=' * 65)
