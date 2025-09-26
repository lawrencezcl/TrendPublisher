-- 数据库初始化脚本
-- 创建数据库（如果不存在）
CREATE DATABASE IF NOT EXISTS content_platform CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE content_platform;

-- 设置时区
SET time_zone = '+00:00';

-- 创建用户表
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE NOT NULL,
    is_superuser BOOLEAN DEFAULT FALSE NOT NULL,
    avatar_url VARCHAR(500),
    bio TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_username (username),
    INDEX idx_email (email),
    INDEX idx_is_active (is_active)
);

-- 创建热点表
CREATE TABLE IF NOT EXISTS hotspots (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    source VARCHAR(100) NOT NULL,
    source_url VARCHAR(1000),
    hot_value INT DEFAULT 0,
    ai_relevance_score DECIMAL(3,2) DEFAULT 0.00,
    sentiment ENUM('positive', 'neutral', 'negative') DEFAULT 'neutral',
    tags JSON,
    summary TEXT,
    keywords JSON,
    status ENUM('active', 'expired', 'hidden') DEFAULT 'active',
    is_bookmarked BOOLEAN DEFAULT FALSE,
    view_count INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_source (source),
    INDEX idx_ai_relevance (ai_relevance_score),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
);

-- 创建热点详情表
CREATE TABLE IF NOT EXISTS hotspot_details (
    id INT AUTO_INCREMENT PRIMARY KEY,
    hotspot_id INT NOT NULL,
    content TEXT,
    images JSON,
    metadata JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_hotspot_id (hotspot_id)
);

-- 创建内容表
CREATE TABLE IF NOT EXISTS contents (
    id INT AUTO_INCREMENT PRIMARY KEY,
    hotspot_id INT NOT NULL,
    user_id INT NOT NULL,
    title VARCHAR(500) NOT NULL,
    content_type ENUM('short_text', 'long_text', 'image', 'video') NOT NULL,
    text_content TEXT,
    images JSON,
    video_url VARCHAR(1000),
    metadata JSON,
    ai_provider ENUM('qwen', 'doubao', 'wanx'),
    generation_prompt TEXT,
    status ENUM('draft', 'generated', 'reviewed', 'published', 'failed') DEFAULT 'draft',
    safety_check_result JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_hotspot_id (hotspot_id),
    INDEX idx_user_id (user_id),
    INDEX idx_status (status),
    INDEX idx_content_type (content_type),
    FOREIGN KEY (hotspot_id) REFERENCES hotspots(id),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- 创建发布记录表
CREATE TABLE IF NOT EXISTS publish_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    content_id INT NOT NULL,
    user_id INT NOT NULL,
    platform VARCHAR(50) NOT NULL,
    platform_post_id VARCHAR(200),
    status VARCHAR(20) NOT NULL,
    publish_url VARCHAR(1000),
    error_message TEXT,
    publish_data JSON,
    response_data JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_content_id (content_id),
    INDEX idx_user_id (user_id),
    INDEX idx_platform (platform),
    INDEX idx_status (status),
    FOREIGN KEY (content_id) REFERENCES contents(id),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- 创建系统配置表
CREATE TABLE IF NOT EXISTS system_configs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    config_key VARCHAR(100) NOT NULL UNIQUE,
    config_value TEXT,
    description VARCHAR(500),
    config_type ENUM('string', 'number', 'boolean', 'json') DEFAULT 'string',
    is_encrypted BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_config_key (config_key)
);

-- 创建AI使用记录表
CREATE TABLE IF NOT EXISTS ai_usage_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    provider ENUM('qwen', 'doubao', 'wanx') NOT NULL,
    operation_type ENUM('text_generation', 'image_generation', 'video_generation') NOT NULL,
    tokens_used INT DEFAULT 0,
    cost_amount DECIMAL(10,4) DEFAULT 0.0000,
    request_data JSON,
    response_data JSON,
    duration_ms INT,
    status ENUM('success', 'failed', 'timeout') NOT NULL,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user_id (user_id),
    INDEX idx_provider (provider),
    INDEX idx_operation_type (operation_type),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- 插入默认管理员用户（密码：admin123，已经过bcrypt加密）
INSERT IGNORE INTO users (username, email, hashed_password, full_name, is_superuser) VALUES 
('admin', 'admin@trendpublisher.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/UnpD5HhzpJjF5QgqC', '系统管理员', TRUE);

-- 插入一些系统默认配置
INSERT IGNORE INTO system_configs (config_key, config_value, description, config_type) VALUES 
('hotspot_collection_interval', '3600', '热点采集间隔（秒）', 'number'),
('max_daily_ai_calls', '1000', '每日AI调用限制', 'number'),
('content_safety_enabled', 'true', '是否启用内容安全检查', 'boolean'),
('ai_providers_priority', '["qwen", "doubao"]', 'AI提供商优先级', 'json');

-- 创建视图：热点统计
CREATE OR REPLACE VIEW hotspot_stats AS
SELECT 
    DATE(created_at) as date,
    source,
    COUNT(*) as count,
    AVG(ai_relevance_score) as avg_ai_relevance,
    COUNT(CASE WHEN is_bookmarked = TRUE THEN 1 END) as bookmarked_count
FROM hotspots 
WHERE status = 'active'
GROUP BY DATE(created_at), source;

-- 创建视图：内容生成统计
CREATE OR REPLACE VIEW content_generation_stats AS
SELECT 
    DATE(created_at) as date,
    content_type,
    ai_provider,
    status,
    COUNT(*) as count
FROM contents 
GROUP BY DATE(created_at), content_type, ai_provider, status;