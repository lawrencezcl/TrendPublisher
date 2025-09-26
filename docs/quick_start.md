# TrendPublisher 快速启动指南

## 🚀 快速开始

### 前提条件
- Docker 20.0+
- Docker Compose 2.0+
- Git

### 1. 克隆项目
```bash
git clone <your-repo-url>
cd TrendPublisher
```

### 2. 配置环境变量
```bash
# 复制环境变量模板
cp backend/.env.example backend/.env

# 编辑环境变量（填入真实的API密钥）
vim backend/.env
```

### 3. 启动开发环境
```bash
# 使用启动脚本
./scripts/start-dev.sh

# 或者手动启动
docker-compose -f docker-compose.dev.yml up -d --build
```

### 4. 初始化数据库
```bash
# 等待服务启动后执行
docker-compose -f docker-compose.dev.yml exec backend python init_db.py init
```

### 5. 访问应用
- **前端界面**: http://localhost:3000
- **API文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health
- **RabbitMQ管理**: http://localhost:15672 (admin/admin123)

### 6. 默认登录信息
- **用户名**: admin
- **密码**: admin123

## 🛠️ 开发命令

### 后端开发
```bash
# 查看后端日志
docker-compose -f docker-compose.dev.yml logs -f backend

# 进入后端容器
docker-compose -f docker-compose.dev.yml exec backend bash

# 运行测试
docker-compose -f docker-compose.dev.yml exec backend pytest

# 数据库迁移
docker-compose -f docker-compose.dev.yml exec backend alembic upgrade head
```

### 前端开发
```bash
# 本地开发（需要先安装依赖）
cd frontend
npm install
npm run dev

# 查看前端构建日志
docker-compose -f docker-compose.dev.yml logs -f frontend
```

### 容器管理
```bash
# 查看所有服务状态
docker-compose -f docker-compose.dev.yml ps

# 重启特定服务
docker-compose -f docker-compose.dev.yml restart backend

# 停止所有服务
docker-compose -f docker-compose.dev.yml down

# 清理所有数据（谨慎使用）
docker-compose -f docker-compose.dev.yml down -v
```

## 📝 开发流程

### 1. 添加新功能
1. 创建功能分支：`git checkout -b feature/new-feature`
2. 开发功能并编写测试
3. 运行测试确保通过：`pytest` 或 `npm test`
4. 提交代码：`git commit -m "feat: add new feature"`
5. 推送分支：`git push origin feature/new-feature`
6. 创建Pull Request

### 2. 数据库操作
```bash
# 创建新迁移
docker-compose exec backend alembic revision --autogenerate -m "add new table"

# 执行迁移
docker-compose exec backend alembic upgrade head

# 回滚迁移
docker-compose exec backend alembic downgrade -1
```

### 3. 调试技巧
- 使用 `pdb.set_trace()` 在Python代码中设置断点
- 使用浏览器开发者工具调试前端
- 查看Docker容器日志定位问题
- 使用Swagger UI测试API接口

## 🔧 故障排除

### 常见问题

#### 1. Docker容器启动失败
```bash
# 检查Docker服务状态
docker info

# 查看详细错误日志
docker-compose -f docker-compose.dev.yml logs

# 重新构建镜像
docker-compose -f docker-compose.dev.yml build --no-cache
```

#### 2. 数据库连接失败
```bash
# 检查MySQL容器状态
docker-compose -f docker-compose.dev.yml ps mysql

# 查看MySQL日志
docker-compose -f docker-compose.dev.yml logs mysql

# 重启MySQL容器
docker-compose -f docker-compose.dev.yml restart mysql
```

#### 3. 前端页面无法访问
```bash
# 检查前端容器状态
docker-compose -f docker-compose.dev.yml ps frontend

# 查看Nginx日志
docker-compose -f docker-compose.dev.yml logs frontend

# 检查端口是否被占用
lsof -i :3000
```

#### 4. API请求失败
- 检查后端服务是否正常运行
- 验证API密钥配置是否正确
- 查看后端错误日志
- 确认前端API基础URL配置

### 端口占用问题
如果遇到端口冲突，可以修改docker-compose.dev.yml中的端口映射：
```yaml
services:
  backend:
    ports:
      - "8001:8000"  # 改为8001端口
  frontend:
    ports:
      - "3001:80"    # 改为3001端口
```

## 📚 参考资料

- [FastAPI官方文档](https://fastapi.tiangolo.com/)
- [React官方文档](https://react.dev/)
- [Ant Design Pro文档](https://pro.ant.design/)
- [Docker Compose文档](https://docs.docker.com/compose/)
- [SQLAlchemy文档](https://docs.sqlalchemy.org/)

## 💬 获取帮助

如果遇到问题：
1. 首先查看项目文档和README
2. 检查相关日志文件
3. 搜索项目issue列表
4. 创建新的issue描述问题

---

**祝开发愉快！** 🎉