"""
测试系统配置 API 请求
"""
import requests
import json

# 后端地址
BASE_URL = 'http://localhost:8000'

print("=" * 60)
print("测试系统配置 API")
print("=" * 60)

# 1. 先登录获取 token
print("\n[1] 登录获取 token...")
login_data = {
    'username': 'admin',
    'password': 'admin123'
}

try:
    response = requests.post(f'{BASE_URL}/api/login/', json=login_data)
    print(f"状态码: {response.status_code}")
    print(f"响应内容: {response.text}")
    
    if response.status_code == 200:
        result = response.json()
        if result.get('code') == 200:
            token = result['data']['token']
            print(f"✓ 登录成功，获取到 token: {token[:20]}...")
        else:
            print(f"✗ 登录失败: {result.get('message')}")
            exit(1)
    else:
        print(f"✗ 登录请求失败")
        exit(1)
except Exception as e:
    print(f"✗ 登录时发生错误: {e}")
    exit(1)

# 2. 使用 token 获取系统配置
print("\n[2] 获取系统配置...")
headers = {
    'Authorization': f'Bearer {token}'
}

try:
    response = requests.get(f'{BASE_URL}/api/system-config/', headers=headers)
    print(f"状态码: {response.status_code}")
    print(f"响应头: {dict(response.headers)}")
    print(f"响应内容: {response.text}")
    
    if response.status_code == 200:
        result = response.json()
        if result.get('code') == 200:
            configs = result['data']
            print(f"\n✓ 成功获取 {len(configs)} 个配置项:")
            for config in configs:
                print(f"  - {config['key']}: {config['value']}")
        else:
            print(f"✗ 获取配置失败: {result.get('message')}")
    else:
        print(f"✗ 请求失败，状态码: {response.status_code}")
        
except Exception as e:
    print(f"✗ 请求时发生错误: {e}")

print("\n" + "=" * 60)
