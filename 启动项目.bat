@echo off
chcp 65001 >nul
cls
echo ====================================================
echo   校园自习室预约占座系统 - 启动脚本
echo ====================================================
echo.

REM 设置项目路径
set PROJECT_DIR=F:\Graduation project
set PYTHON_PATH="D:\Program Files\anaconda3\python.exe"
set NODE_DIR=F:\Graduation project\nodejs
set REDIS_DIR=F:\Graduation project\Redis-x64-5.0.14.1

echo [1/4] 检查 Redis 服务...
netstat -ano | findstr ":6379" >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo ✓ Redis 服务已在运行 (端口 6379)
) else (
    echo ✗ Redis 服务未运行，正在启动...
    start "Redis Server" cmd /k "cd /d "%REDIS_DIR%" && redis-server.exe redis.windows.conf"
    timeout /t 2 >nul
    echo ✓ Redis 服务已启动
)

echo.
echo [2/4] 检查后端服务...
netstat -ano | findstr ":8000" >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo ✓ 后端服务已在运行 (端口 8000)
) else (
    echo ✗ 后端服务未运行，正在启动...
    start "Django Backend" cmd /k "cd /d "%PROJECT_DIR%" && %PYTHON_PATH% manage.py runserver 0.0.0.0:8000"
    timeout /t 3 >nul
    echo ✓ 后端服务已启动
)

echo.
echo [3/4] 检查前端服务...
netstat -ano | findstr ":8080" >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo ✓ 前端服务已在运行 (端口 8080)
) else (
    echo ✗ 前端服务未运行，正在启动...
    start "Vue Frontend" cmd /k "cd /d "%PROJECT_DIR%\study_room_frontend" && set PATH=%NODE_DIR%;%%PATH%% && npm run serve"
    timeout /t 5 >nul
    echo ✓ 前端服务已启动
)

echo.
echo [4/4] 启动 Celery 定时任务...
REM 检查 Celery Worker 是否在运行
tasklist /fi "imagename eq python.exe" /v | findstr "celery" >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ✗ Celery 服务未运行，正在启动...
    start "Celery Worker" cmd /k "cd /d "%PROJECT_DIR%" && %PYTHON_PATH% -m celery -A study_room_backend worker -l info --pool=solo"
    start "Celery Beat" cmd /k "cd /d "%PROJECT_DIR%" && %PYTHON_PATH% -m celery -A study_room_backend beat -l info"
    timeout /t 3 >nul
    echo ✓ Celery 定时任务服务已启动
) else (
    echo ✓ Celery 定时任务服务已在运行
)

echo.
echo ====================================================
echo   服务信息
echo ====================================================
echo.
echo  🔴 Redis 缓存:   http://localhost:6379/
echo  📡 后端 API:     http://localhost:8000/api/
echo  🔧 管理后台:     http://localhost:8000/admin/
echo  🌐 前端页面:     http://localhost:8080/
echo  ⏰ 定时任务:    每5分钟自动检查（Celery）
echo.
echo  👤 测试账号:
echo     管理员: admin / admin123
echo     学生:   20210001 / 123456
echo.
echo ====================================================
echo.
echo 正在打开浏览器...
timeout /t 2 >nul

REM 打开浏览器
start http://localhost:8080/

echo.
echo ✓ 项目已成功启动！
echo.
echo 按任意键退出此窗口（服务将继续运行）...
pause >nul
