# 校园自习室预约占座系统 - 部署启动文档

## 一、系统简介

基于 Django + Vue 的校园自习室预约占座系统，适用于高校场景的 PC 端网页应用。

**技术栈：**
- 后端：Python 3.8+、Django 4.2、Django REST Framework、MySQL 5.7+
- 前端：Vue 3、Element Plus、Axios、Vue Router

---

## 二、环境准备

### 1. Python 环境
- Python 3.8 或更高版本
- pip 包管理工具

### 2. Node.js 环境
- 已在项目目录下：`F:\Graduation project\nodejs`

### 3. MySQL 数据库
- MySQL 5.7 或更高版本
- 数据库密码：123456（root用户）

### 4. Redis（可选）
- 已在项目目录下：`F:\Graduation project\Redis-x64-5.0.14.1`

---

## 三、后端部署步骤

### 1. 安装 Python 依赖

打开 PowerShell，执行：

```powershell
cd "F:\Graduation project"
pip install -r requirements.txt
```

### 2. 创建数据库

启动 MySQL 服务，执行数据库初始化脚本：

```powershell
# 方式一：使用 MySQL 命令行
mysql -u root -p123456 < init_database.sql

# 方式二：手动登录 MySQL 执行
mysql -u root -p
# 输入密码 123456 后，执行：
source F:/Graduation project/init_database.sql;
```

### 3. 数据库迁移

```powershell
cd "F:\Graduation project"
python manage.py makemigrations
python manage.py migrate
```

### 4. 启动后端服务

```powershell
python manage.py runserver 0.0.0.0:8000
```

**启动成功标志：**
- 终端显示：`Starting development server at http://0.0.0.0:8000/`
- 可以通过浏览器访问：`http://localhost:8000/admin/`

---

## 四、前端部署步骤

### 1. 安装前端依赖

打开**新的** PowerShell 窗口，执行：

```powershell
cd "F:\Graduation project\study_room_frontend"
$env:PATH="F:\Graduation project\nodejs;$env:PATH"
npm install
```

**注意：** 首次安装可能需要 5-10 分钟，请耐心等待。

### 2. 启动前端开发服务器

```powershell
npm run serve
```

**启动成功标志：**
- 终端显示：`App running at: http://localhost:8080/`
- 自动打开浏览器访问：`http://localhost:8080/`

---

## 五、系统访问

### 访问地址
- 前端访问地址：http://localhost:8080/
- 后端 API 地址：http://localhost:8000/api/
- 后端管理后台：http://localhost:8000/admin/

### 测试账号

**管理员账号：**
- 用户名：`admin`
- 密码：`admin123`

**学生账号：**
- 用户名：`20210001`、`20210002`、`20210003`
- 密码：`123456`

---

## 六、功能说明

### 学生端功能
1. **座位查询**：按楼栋、楼层、自习室筛选座位，查看座位状态
2. **预约座位**：选择座位和时间段进行预约（单次最长2小时）
3. **我的预约**：查看待签到、已签到、已取消的预约记录
4. **签到功能**：到馆后输入座位号完成签到
5. **取消预约**：预约开始前可取消预约
6. **个人中心**：查看个人信息和违规记录

### 管理员端功能
1. **数据统计**：查看今日预约统计、座位使用率、违规统计
2. **自习室管理**：添加、编辑、删除自习室
3. **座位管理**：为自习室添加、编辑、删除座位
4. **学生管理**：添加、删除学生账号
5. **预约管理**：查看所有预约记录
6. **违规管理**：查看和管理违规记录
7. **系统配置**：设置预约时长、违规阈值等参数

---

## 七、常见问题

### 1. 后端启动失败

**问题：** `ModuleNotFoundError: No module named 'xxx'`
**解决：** 重新安装依赖
```powershell
pip install -r requirements.txt
```

**问题：** `django.db.utils.OperationalError: (2003, "Can't connect to MySQL server")`
**解决：** 
- 检查 MySQL 服务是否启动
- 检查 `study_room_backend/settings.py` 中的数据库配置是否正确

### 2. 前端启动失败

**问题：** `npm: command not found`
**解决：** 检查 Node.js 路径是否正确
```powershell
$env:PATH="F:\Graduation project\nodejs;$env:PATH"
```

**问题：** 前端页面无法访问后端 API
**解决：** 
- 确保后端服务已启动（端口 8000）
- 检查前端 `vue.config.js` 中的代理配置

### 3. 数据库问题

**问题：** 数据库初始化失败
**解决：** 
1. 确认 MySQL 服务已启动
2. 确认密码为 `123456`
3. 手动创建数据库：
```sql
CREATE DATABASE study_room_db DEFAULT CHARACTER SET utf8mb4;
```
4. 然后执行 Django 迁移：
```powershell
python manage.py migrate
```

---

## 八、开发注意事项

1. **同时运行前后端**：需要开启两个终端窗口，分别运行后端和前端服务
2. **端口占用**：确保 8000 和 8080 端口未被占用
3. **跨域问题**：已在后端配置 CORS，前端通过代理访问后端 API
4. **热更新**：前端代码修改后会自动刷新，后端代码修改后需手动重启服务

---

## 九、项目目录结构

```
F:\Graduation project\
├── study_room_backend/          # Django 后端项目
│   ├── study_room_backend/      # 项目配置
│   │   ├── settings.py          # 设置文件
│   │   ├── urls.py              # 主路由
│   │   └── wsgi.py              # WSGI 配置
│   └── api/                     # API 应用
│       ├── models.py            # 数据模型
│       ├── views.py             # 视图函数
│       ├── serializers.py       # 序列化器
│       ├── urls.py              # API 路由
│       └── admin.py             # 后台管理
├── study_room_frontend/         # Vue 前端项目
│   ├── src/
│   │   ├── views/               # 页面组件
│   │   ├── layouts/             # 布局组件
│   │   ├── api/                 # API 接口
│   │   ├── router/              # 路由配置
│   │   └── utils/               # 工具函数
│   ├── public/                  # 静态资源
│   └── package.json             # 依赖配置
├── manage.py                    # Django 管理脚本
├── requirements.txt             # Python 依赖
├── init_database.sql            # 数据库初始化脚本
└── README.md                    # 本文档
```

---

## 十、技术支持

如遇到问题，请检查：
1. Python 版本是否 >= 3.8
2. MySQL 服务是否正常运行
3. 依赖包是否完整安装
4. 端口 8000 和 8080 是否被占用

祝您使用愉快！
