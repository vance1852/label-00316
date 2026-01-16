-- 文件收集系统数据库初始化脚本
-- Database: MySQL 8.0+

-- 创建数据库
CREATE DATABASE IF NOT EXISTS file_collector 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

USE file_collector;

-- 文件记录表
CREATE TABLE IF NOT EXISTS file_record (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    original_name VARCHAR(255) NOT NULL COMMENT '原始文件名',
    stored_name VARCHAR(255) NOT NULL COMMENT '存储文件名(UUID)',
    file_path VARCHAR(500) NOT NULL COMMENT '文件存储路径',
    file_size BIGINT NOT NULL COMMENT '文件大小(bytes)',
    file_type VARCHAR(100) DEFAULT '' COMMENT '文件MIME类型',
    uploader_ip VARCHAR(45) DEFAULT NULL COMMENT '上传者IP地址',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '上传时间',
    
    INDEX idx_created_at (created_at DESC),
    INDEX idx_file_type (file_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='文件上传记录表';
