# 校园自习室预约占座系统 - 前端启动脚本

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "  校园自习室预约占座系统 - 前端启动  " -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# 设置执行策略（允许运行本地脚本）
Write-Host "[0/3] 检查脚本执行策略..." -ForegroundColor Yellow
try {
    Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser -Force -ErrorAction SilentlyContinue
    Write-Host "✓ 脚本执行策略已配置" -ForegroundColor Green
} catch {
    Write-Host "! 无法设置执行策略，如遇到错误请以管理员身份运行" -ForegroundColor Yellow
}

# 切换到前端项目目录
Set-Location "F:\Graduation project\study_room_frontend"

# 设置 Node.js 环境变量
$env:PATH = "F:\Graduation project\nodejs;$env:PATH"

# 检查 Node.js 是否可用
Write-Host "[1/3] 检查 Node.js 环境..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version
    Write-Host "✓ Node.js 已配置: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Node.js 未找到" -ForegroundColor Red
    Write-Host "请检查 nodejs 文件夹是否存在于项目目录" -ForegroundColor Red
    pause
    exit
}

# 检查依赖是否安装
Write-Host ""
Write-Host "[2/3] 检查依赖包..." -ForegroundColor Yellow
if (-Not (Test-Path "node_modules")) {
    Write-Host "✗ 依赖包未安装，请先运行 npm install" -ForegroundColor Red
    Write-Host "运行命令: npm install" -ForegroundColor Yellow
    pause
    exit
}
Write-Host "✓ 依赖检查完成" -ForegroundColor Green

# 启动前端服务
Write-Host ""
Write-Host "[3/3] 启动前端服务..." -ForegroundColor Yellow
Write-Host ""
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "  前端服务启动中，请稍候...          " -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "访问地址: http://localhost:8080/" -ForegroundColor Green
Write-Host ""
Write-Host "测试账号:" -ForegroundColor Yellow
Write-Host "  管理员 - 用户名: admin   密码: admin123" -ForegroundColor White
Write-Host "  学生   - 用户名: 20210001 密码: 123456" -ForegroundColor White
Write-Host ""
Write-Host "按 Ctrl+C 停止服务" -ForegroundColor Yellow
Write-Host ""

# 启动 Vue 开发服务器
npm run serve
