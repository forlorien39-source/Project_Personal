# Celery 定时任务启动说明

## 定时任务列表

### 1. 信用分恢复任务
- **任务名称**: `restore_credit_score`
- **执行频率**: 每天午夜 00:00
- **功能**: 为所有信用分低于100分的用户恢复1分信用分

### 2. 超时占座检查任务
- **任务名称**: `check_timeout_bookings`
- **执行频率**: 每5分钟
- **功能**: 
  - 检查并处理超过预约开始时间30分钟仍未签到的预约
  - 检查并处理临时离开超过15分钟仍未返回的预约
  - 自动扣除相应的信用分
  - 自动释放座位

### 3. 超时提醒任务
- **任务名称**: `send_timeout_reminders`
- **执行频率**: 每2分钟
- **功能**: 
  - **预约开始提醒**：预约开始前8-10分钟发送签到提醒
  - **签到超时警告**：预约开始后10-12分钟未签到，发送警告通知
  - **临时离开提醒**：临时离开12-13分钟时，发送超时提醒

## 启动方式

### 方式一：使用 Celery（推荐用于生产环境）

1. **确保 Redis 服务已启动**
   ```bash
   # 启动 Redis（如果未启动）
   cd "F:\Graduation project\Redis-x64-5.0.14.1"
   .\redis-server.exe redis.windows.conf
   ```

2. **启动 Celery Worker**（处理任务）
   ```bash
   cd "F:\Graduation project"
   celery -A study_room_backend worker -l info --pool=solo
   ```
   
   注意：Windows下需要添加 `--pool=solo` 参数

3. **启动 Celery Beat**（定时任务调度器）
   在新的终端窗口中执行：
   ```bash
   cd "F:\Graduation project"
   celery -A study_room_backend beat -l info
   ```

### 方式二：手动执行命令（用于测试）

```bash
# 恢复信用分
python manage.py restore_credit_score

# 检查超时预约
python manage.py check_timeout_bookings

# 发送超时提醒
python manage.py send_timeout_reminders
```

## 注意事项

1. Celery Beat 和 Celery Worker 需要同时运行才能执行定时任务
2. 确保 Redis 服务正常运行
3. 生产环境建议将 Celery 作为后台服务运行
4. 可以通过查看终端日志来监控任务执行情况

## 验证任务是否正常运行

1. 查看 Celery Beat 终端，应该能看到定时任务的调度信息
2. 查看 Celery Worker 终端，应该能看到任务执行的日志
3. 手动执行测试命令验证功能是否正常
