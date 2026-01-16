# 文件收集系统 - 项目设计文档

## 1. 系统架构

```mermaid
flowchart TD
    subgraph Frontend["前端 (Vue 3 + Vite)"]
        A[上传页面] --> B[文件选择组件]
        A --> C[进度条组件]
        A --> D[历史记录组件]
    end

    subgraph Backend["后端 (Django)"]
        E[FileUploadView] --> F[FileService]
        G[FileListView] --> F
        F --> H[FileRecord Model]
    end

    subgraph Storage["存储层"]
        H --> I[(MySQL)]
        F --> J[文件系统/media]
    end

    Frontend -->|REST API| Backend
```

## 2. ER 图

```mermaid
erDiagram
    FILE_RECORD {
        bigint id PK "主键"
        varchar original_name "原始文件名"
        varchar stored_name "存储文件名(UUID)"
        varchar file_path "文件路径"
        bigint file_size "文件大小(bytes)"
        varchar file_type "文件MIME类型"
        varchar uploader_ip "上传者IP"
        datetime created_at "上传时间"
    }
```

## 3. 接口清单

### FileController

| 方法   | 路径                 | 描述             |
| ------ | -------------------- | ---------------- |
| POST   | `/api/files/upload/` | 上传文件         |
| GET    | `/api/files/`        | 获取上传历史列表 |
| GET    | `/api/files/{id}/`   | 获取单个文件信息 |
| DELETE | `/api/files/{id}/`   | 删除文件         |

### 请求/响应格式

#### POST /api/files/upload/

- Request: `multipart/form-data` with `file` field
- Response:

```json
{
  "code": 200,
  "message": "上传成功",
  "data": {
    "id": 1,
    "original_name": "document.pdf",
    "file_size": 102400,
    "created_at": "2024-01-15T10:30:00Z"
  }
}
```

#### GET /api/files/

- Response:

```json
{
  "code": 200,
  "data": {
    "total": 10,
    "items": [
      {
        "id": 1,
        "original_name": "document.pdf",
        "file_size": 102400,
        "file_type": "application/pdf",
        "created_at": "2024-01-15T10:30:00Z"
      }
    ]
  }
}
```

## 4. UI/UX 规范

### 色彩系统

- 主色调: `#409EFF` (科技蓝)
- 成功色: `#67C23A`
- 警告色: `#E6A23C`
- 危险色: `#F56C6C`
- 背景色: `#F5F7FA`
- 卡片背景: `#FFFFFF`
- 文字主色: `#303133`
- 文字次色: `#909399`

### 布局规范

- 页面最大宽度: `1200px`
- 卡片圆角: `8px`
- 卡片阴影: `0 2px 12px rgba(0, 0, 0, 0.1)`
- 间距基数: `8px` (8/16/24/32)

### 字体规范

- 主字体: `'Helvetica Neue', Helvetica, 'PingFang SC', Arial, sans-serif`
- 标题字号: `24px / 20px / 16px`
- 正文字号: `14px`
- 辅助字号: `12px`
