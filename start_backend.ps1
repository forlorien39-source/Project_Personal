# 校园自习室预约占座系统 - 后端启动脚本

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "  校园自习室预约占座系统 - 后端启动  " -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# 切换到项目目录
Set-Location "F:\Graduation project"

# Python 路径配置
$PYTHON_PATH = "D:\Program Files\anaconda3\python.exe"

# 检查 Python 是否存在
Write-Host "[1/3] 检查 Python 环境..." -ForegroundColor Yellow
if (Test-Path $PYTHON_PATH) {
    $pythonVersion = & $PYTHON_PATH --version
    Write-Host "✓ Python 已找到: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "✗ Python 未找到，路径: $PYTHON_PATH" -ForegroundColor Red
    Write-Host "请检查 Anaconda 安装路径" -ForegroundColor Red
    pause
    exit
}

# 检查依赖是否安装
Write-Host ""
Write-Host "[2/3] 检查依赖包..." -ForegroundColor Yellow
$checkDjango = & $PYTHON_PATH -c "import django" 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Django 未安装，请先安装依赖包" -ForegroundColor Red
    Write-Host "运行命令: pip install -r requirements.txt" -ForegroundColor Yellow
    pause
    exit
}
Write-Host "✓ 依赖检查完成" -ForegroundColor Green

# 启动后端服务
Write-Host ""
Write-Host "[3/3] 启动后端服务..." -ForegroundColor Yellow
Write-Host ""
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "  后端服务启动中，请稍候...          " -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "访问地址: http://localhost:8000/" -ForegroundColor Green
Write-Host "管理后台: http://localhost:8000/admin/" -ForegroundColor Green
Write-Host "API 文档: http://localhost:8000/api/" -ForegroundColor Green
Write-Host ""
Write-Host "按 Ctrl+C 停止服务" -ForegroundColor Yellow
Write-Host ""

# 启动 Django 服务器
& $PYTHON_PATH manage.py runserver 0.0.0.0:8000
