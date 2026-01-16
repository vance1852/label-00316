# 文件收集系统 (File Collector)

## How to Run

```bash
# 使用 Docker Compose 一键启动
docker-compose up --build -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

## Services

| 服务     | 端口 | 说明          |
| -------- | ---- | ------------- |
| Frontend | 8081 | 前端页面入口  |
| Backend  | 8000 | 后端 API 服务 |
| MySQL    | 3306 | 数据库服务    |

访问地址：http://localhost:8081

## 测试账号

本系统无需登录，用户可直接上传文件。

## 题目内容

帮我用 Django 写一个用于收集文件的网站，用户无需登录即可上传文件，文件上传需要进度条，上传后需要提醒上传成功，提供上传历史记录。

---

## 项目介绍

一个简洁的文件收集网站，用户无需登录即可上传文件，支持上传进度显示和历史记录查看。

### 技术栈

- **后端**: Django 4.2 + Django REST Framework + MySQL 8.0
- **前端**: Vue 3 + Vite + Element Plus + Axios
- **部署**: Docker + Docker Compose + Nginx

### 项目结构

```
label-00316/
├── backend/                 # Django 后端
│   ├── config/             # 项目配置
│   ├── apps/
│   │   └── files/          # 文件管理应用
│   ├── utils/              # 工具类
│   ├── Dockerfile
│   ├── manage.py
│   └── requirements.txt
├── frontend/               # Vue 前端
│   ├── src/
│   │   ├── api/           # API 接口
│   │   ├── components/    # 组件
│   │   ├── stores/        # Pinia 状态
│   │   └── styles/        # 样式
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
├── database/               # 数据库脚本
│   └── schema.sql
├── docs/                   # 文档
├── docker-compose.yml
└── README.md
```

### 功能特性

- ✅ 文件拖拽/点击上传
- ✅ 实时上传进度条
- ✅ 上传成功/失败提醒
- ✅ 上传历史记录列表
- ✅ 文件大小格式化显示
- ✅ 响应式布局设计
- ✅ Docker 一键部署

### 本地开发（非 Docker）

#### 1. 数据库准备

```sql
CREATE DATABASE file_collector CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

#### 2. 后端启动

```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate
# Linux/Mac: source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

#### 3. 前端启动

```bash
cd frontend
npm install
npm run dev
```
