-- 文件收集系统数据库初始化脚本
-- Database: MySQL 8.0+

CREATE DATABASE IF NOT EXISTS file_collector 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

USE file_collector;

-- 收集任务表
CREATE TABLE IF NOT EXISTS collection_task (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    title VARCHAR(200) NOT NULL COMMENT '任务标题',
    description TEXT DEFAULT '' COMMENT '任务描述说明',
    task_code VARCHAR(8) NOT NULL UNIQUE COMMENT '短链接标识(8位)',
    deadline DATETIME NOT NULL COMMENT '截止时间',
    allowed_types VARCHAR(100) NOT NULL COMMENT '允许的文件类型(逗号分隔: image,document,video,audio,archive,all)',
    max_file_size BIGINT NOT NULL COMMENT '单文件最大字节数',
    max_file_count INT NOT NULL COMMENT '最大收集文件数',
    status VARCHAR(10) NOT NULL DEFAULT 'active' COMMENT '状态: active=进行中, closed=已关闭',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',

    INDEX idx_task_code (task_code),
    INDEX idx_status (status),
    INDEX idx_deadline (deadline),
    INDEX idx_created_at (created_at DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='文件收集任务表';

-- 文件记录表
CREATE TABLE IF NOT EXISTS file_record (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    original_name VARCHAR(255) NOT NULL COMMENT '原始文件名',
    stored_name VARCHAR(255) NOT NULL COMMENT '存储文件名(UUID)',
    file_path VARCHAR(500) NOT NULL COMMENT '文件存储路径',
    file_size BIGINT NOT NULL COMMENT '文件大小(bytes)',
    file_type VARCHAR(100) DEFAULT '' COMMENT '文件MIME类型',
    uploader_ip VARCHAR(45) DEFAULT NULL COMMENT '上传者IP地址',
    task_id BIGINT DEFAULT NULL COMMENT '关联收集任务ID',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '上传时间',

    INDEX idx_created_at (created_at DESC),
    INDEX idx_file_type (file_type),
    INDEX idx_task_id (task_id),
    CONSTRAINT fk_task_id FOREIGN KEY (task_id) REFERENCES collection_task(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='文件上传记录表';
