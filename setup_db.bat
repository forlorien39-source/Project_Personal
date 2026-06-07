@echo off
chcp 65001 >nul
echo =====================================
echo   正在创建数据库表...
echo =====================================
echo.

REM 尝试找到 MySQL 可执行文件
set MYSQL_PATH=

REM 常见的 MySQL 安装路径
if exist "C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" (
    set MYSQL_PATH=C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe
)
if exist "C:\Program Files\MySQL\MySQL Server 5.7\bin\mysql.exe" (
    set MYSQL_PATH=C:\Program Files\MySQL\MySQL Server 5.7\bin\mysql.exe
)
if exist "D:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" (
    set MYSQL_PATH=D:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe
)

if "%MYSQL_PATH%"=="" (
    echo MySQL 可执行文件未找到！
    echo 请手动执行以下命令：
    echo mysql -u root -p123456 ^< "F:\Graduation project\create_tables.sql"
    pause
    exit /b 1
)

echo 找到 MySQL: %MYSQL_PATH%
echo.
echo 正在执行 SQL 脚本...
"%MYSQL_PATH%" -u root -p123456 < "F:\Graduation project\create_tables.sql"

if %ERRORLEVEL% EQU 0 (
    echo.
    echo =====================================
    echo   数据库表创建成功！
    echo =====================================
    echo.
    echo 测试账号：
    echo   管理员: admin / admin123
    echo   学生: 20210001 / 123456
    echo.
    echo 后端已运行在: http://localhost:8000/
    echo 请访问: http://localhost:8000/admin/ 登录
    echo.
) else (
    echo.
    echo 数据库创建失败！请检查 MySQL 服务是否启动
    echo.
)

pause
