# TrendPublisher - AI内容发布平台

TrendPublisher是一个基于AI的内容发布平台，支持热点采集、AI内容生成和多平台分发。

## 安全特性

### 认证和授权
- JWT令牌认证机制
- 密码强度验证（要求大小写字母、数字）
- 账户锁定机制（5次失败尝试后锁定30分钟）
- 登录失败次数跟踪
- IP地址记录

### API安全
- 速率限制保护（使用slowapi）
- CORS配置
- 受信任主机验证
- 安全响应头设置
- 输入验证和数据清理

### 数据安全
- 密码哈希存储（bcrypt）
- 敏感信息环境变量化
- 数据库连接池配置
- SQL注入防护（使用SQLAlchemy ORM）

### 开发安全实践
- 环境变量配置文件分离
- .gitignore文件防止敏感信息泄露
- 错误处理不暴露敏感信息
- 生产环境安全配置

## 技术栈

### 后端
- **框架**: FastAPI 0.104.1
- **数据库**: MySQL 8.0 + SQLAlchemy 2.0.23
- **缓存**: Redis 7.0
- **消息队列**: RabbitMQ 3.12
- **认证**: JWT + bcrypt
- **任务队列**: Celery 5.3.4

### 前端
- **框架**: React 18
- **类型**: TypeScript
- **UI库**: Ant Design Pro
- **状态管理**: Redux Toolkit

### 部署
- **容器化**: Docker + Docker Compose
- **环境**: Python 3.11
- **代理**: Nginx（生产环境）

## 快速开始

### 环境准备
1. 确保已安装 Docker 和 Docker Compose
2. 复制环境变量配置文件：
   ```bash
   cp .env.example .env
   ```
3. 修改 `.env` 文件中的密码和密钥

### 开发环境运行
```bash
# 启动所有服务
docker-compose -f docker-compose.dev.yml up --build

# 访问应用
# 后端API: http://localhost:8000
# 前端界面: http://localhost:3000
# RabbitMQ管理界面: http://localhost:15672
```

### 虚拟环境开发
```bash
# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r backend/requirements.txt

# 运行后端
cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 安全配置

### 环境变量
确保在生产环境中配置以下安全相关的环境变量：

```bash
# 数据库密码
MYSQL_ROOT_PASSWORD=your_secure_mysql_password_here

# 消息队列密码
RABBITMQ_PASSWORD=your_secure_rabbitmq_password_here

# JWT密钥（至少32个字符）
JWT_SECRET_KEY=your_jwt_secret_key_at_least_32_characters_long_for_production

# 加密密钥
ENCRYPT_KEY=your_encrypt_key_at_least_32_characters_long_for_production
```

### 生产部署注意事项
1. 更改所有默认密码
2. 使用HTTPS协议
3. 配置防火墙规则
4. 定期更新依赖包
5. 启用日志监控
6. 配置备份策略

## API文档

启动服务后，可以访问以下地址查看API文档：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 测试

```bash
# 运行测试
source venv/bin/activate
pytest backend/app/tests/ -v

# 运行测试并生成覆盖率报告
pytest backend/app/tests/ --cov=backend/app --cov-report=html
```

## 项目结构

```
TrendPublisher/
├── backend/                 # 后端应用
│   ├── app/
│   │   ├── api/            # API路由
│   │   ├── core/           # 核心配置
│   │   ├── models/         # 数据模型
│   │   ├── schemas/        # Pydantic模式
│   │   ├── services/       # 业务逻辑
│   │   └── tests/          # 测试用例
│   ├── requirements.txt    # Python依赖
│   └── Dockerfile         # Docker配置
├── frontend/               # 前端应用
├── docker-compose.dev.yml  # 开发环境配置
├── .env.example           # 环境变量示例
├── .gitignore            # Git忽略文件
└── README.md             # 项目说明
```

## 安全改进记录

### 已修复的安全问题
1. ✅ 硬编码密码问题 - 已替换为环境变量
2. ✅ Pydantic版本兼容性 - 已升级到v2
3. ✅ 添加密码强度验证
4. ✅ 实现账户锁定机制
5. ✅ 添加API速率限制
6. ✅ 配置安全响应头
7. ✅ 改进错误处理
8. ✅ 添加登录失败跟踪

### 计划的安全改进
- [ ] 添加双因素认证（2FA）
- [ ] 实现密码过期策略
- [ ] 添加操作日志审计
- [ ] 集成CAPTCHA验证
- [ ] 实现会话管理
- [ ] 添加威胁检测

## 贡献指南

1. Fork 项目
2. 创建功能分支
3. 提交更改
4. 推送到分支
5. 创建 Pull Request

## 许可证

本项目采用 MIT 许可证。详见 LICENSE 文件。

## 联系方式

如有问题或建议，请通过以下方式联系：
- 创建 Issue
- 发送邮件至项目维护者

---

**注意**: 这是一个开发版本，生产环境部署前请确保完成所有安全配置。