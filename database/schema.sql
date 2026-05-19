-- 文件收集系统数据库初始化脚本
-- Database: MySQL 8.0+

-- 创建数据库
CREATE DATABASE IF NOT EXISTS file_collector 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

USE file_collector;

-- 收集任务表
CREATE TABLE IF NOT EXISTS collect_task (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    title VARCHAR(200) NOT NULL COMMENT '任务标题',
    description TEXT COMMENT '任务描述说明',
    task_code VARCHAR(16) NOT NULL UNIQUE COMMENT '短链接标识(8位随机字母数字)',
    deadline DATETIME DEFAULT NULL COMMENT '截止时间，NULL表示无截止时间',
    allowed_file_types VARCHAR(200) DEFAULT 'all' COMMENT '允许的文件类型：image/document/video/audio/archive/all，多个用逗号分隔',
    max_file_size BIGINT DEFAULT 104857600 COMMENT '单文件大小限制(bytes)，默认100MB',
    max_file_count INT DEFAULT 0 COMMENT '最大收集文件数量，0表示不限制',
    status TINYINT DEFAULT 1 COMMENT '状态：1-进行中，0-已关闭',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    
    INDEX idx_task_code (task_code),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='文件收集任务表';

-- 文件记录表
CREATE TABLE IF NOT EXISTS file_record (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    task_id BIGINT DEFAULT NULL COMMENT '关联的收集任务ID',
    original_name VARCHAR(255) NOT NULL COMMENT '原始文件名',
    stored_name VARCHAR(255) NOT NULL COMMENT '存储文件名(UUID)',
    file_path VARCHAR(500) NOT NULL COMMENT '文件存储路径',
    file_size BIGINT NOT NULL COMMENT '文件大小(bytes)',
    file_type VARCHAR(100) DEFAULT '' COMMENT '文件MIME类型',
    uploader_ip VARCHAR(45) DEFAULT NULL COMMENT '上传者IP地址',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '上传时间',
    
    INDEX idx_task_id (task_id),
    INDEX idx_created_at (created_at DESC),
    INDEX idx_file_type (file_type),
    FOREIGN KEY (task_id) REFERENCES collect_task(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='文件上传记录表';
