# 自习室图片上传功能说明

## 功能概述

管理员可以在自习室管理页面为每个自习室上传本地图片，图片会存储在服务器的 `media/study_rooms/` 目录中，学生端可以查看对应的图片。

## 技术实现

### 后端
- **模型字段**: `StudyRoom.image` 使用 `ImageField`，存储在 `media/study_rooms/` 目录
- **图片访问**: 通过 `/media/study_rooms/{filename}` URL访问
- **文件验证**: 
  - 只允许图片文件（image/*）
  - 文件大小限制：5MB
- **API端点**:
  - `POST /api/study-rooms/` - 创建自习室（可同时上传图片）
  - `PATCH /api/study-rooms/{id}/` - 更新自习室（可同时上传图片）
  - `POST /api/study-rooms/{id}/upload-image/` - 单独上传图片

### 前端
- **管理员端**: 在添加/编辑自习室对话框中可以上传图片
- **学生端**: 自动显示自习室图片（如果有）

## 使用方法

### 管理员上传图片

1. 登录管理员账号
2. 进入"自习室管理"页面
3. 点击"添加自习室"或"编辑"按钮
4. 在对话框中找到"自习室图片"字段
5. 点击上传区域选择图片文件
6. 图片会自动预览
7. 点击"确定"保存

### 图片要求

- **文件类型**: JPG、PNG、GIF等图片格式
- **文件大小**: 不超过5MB
- **建议尺寸**: 800x600像素（最佳显示效果）

## 文件存储

- **存储位置**: `F:\Graduation project\media\study_rooms\`
- **文件命名**: Django自动生成唯一文件名
- **访问URL**: `http://localhost:8000/media/study_rooms/{filename}`

## 注意事项

1. **首次使用**: 需要安装Pillow库：`pip install Pillow==10.1.0`
2. **媒体文件访问**: 开发环境下已配置自动提供媒体文件访问
3. **生产环境**: 需要配置Web服务器（如Nginx）来提供媒体文件访问
4. **图片删除**: 删除自习室时，关联的图片文件不会自动删除（需要手动清理）

## 数据库迁移

已创建迁移文件：`api/migrations/0006_alter_studyroom_image.py`

如果数据库已存在数据，需要运行：
```bash
python manage.py migrate
```

## 测试

1. 使用管理员账号登录
2. 添加或编辑一个自习室
3. 上传一张图片
4. 保存后，在学生端查看该自习室，应该能看到上传的图片






















