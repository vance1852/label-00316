# 文件收集系统 (File Collector)

一个简洁的文件收集网站，用户无需登录即可上传文件，支持上传进度显示和历史记录查看。

## 技术栈

- **后端**: Django 4.2 + Django REST Framework + MySQL 8.0
- **前端**: Vue 3 + Vite + Element Plus + Axios

## 项目结构

```
label-00316/
├── backend/                 # Django 后端
│   ├── config/             # 项目配置
│   ├── apps/
│   │   └── files/          # 文件管理应用
│   ├── utils/              # 工具类
│   ├── manage.py
│   └── requirements.txt
├── frontend/               # Vue 前端
│   ├── src/
│   │   ├── api/           # API 接口
│   │   ├── components/    # 组件
│   │   ├── views/         # 页面
│   │   ├── stores/        # Pinia 状态
│   │   └── styles/        # 样式
│   ├── package.json
│   └── vite.config.js
└── docs/                   # 文档
```

## 快速启动

### 1. 数据库准备

```sql
-- 创建数据库
CREATE DATABASE file_collector CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 2. 后端启动

```bash
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 修改数据库配置 (config/settings.py 中的 DATABASES)

# 执行迁移
python manage.py migrate

# 启动服务 (默认端口 8000)
python manage.py runserver
```

### 3. 前端启动

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器 (默认端口 5173)
npm run dev
```

### 4. 访问系统

- 前端页面: http://localhost:5173
- 后端 API: http://localhost:8000/api/

## 功能特性

- ✅ 文件拖拽/点击上传
- ✅ 实时上传进度条
- ✅ 上传成功/失败提醒
- ✅ 上传历史记录列表
- ✅ 文件大小格式化显示
- ✅ 响应式布局设计
