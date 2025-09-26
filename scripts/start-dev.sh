#!/bin/bash
# 启动开发环境脚本

echo "🚀 启动TrendPublisher开发环境..."

# 检查Docker是否运行
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker未运行，请先启动Docker"
    exit 1
fi

# 检查docker-compose是否存在
if ! command -v docker-compose &> /dev/null; then
    echo "❌ docker-compose未安装"
    exit 1
fi

# 创建必要的目录
echo "📁 创建必要的目录..."
mkdir -p backend/logs
mkdir -p backend/uploads

# 启动服务
echo "🐳 启动Docker服务..."
docker-compose -f docker-compose.dev.yml up -d

# 等待服务启动
echo "⏳ 等待服务启动..."
sleep 10

# 检查服务状态
echo "📊 检查服务状态..."
docker-compose -f docker-compose.dev.yml ps

echo ""
echo "✅ 开发环境启动完成！"
echo ""
echo "📖 访问地址："
echo "  - API文档: http://localhost:8000/docs"
echo "  - ReDoc文档: http://localhost:8000/redoc"
echo "  - 健康检查: http://localhost:8000/health"
echo "  - RabbitMQ管理: http://localhost:15672 (admin/admin123)"
echo ""
echo "🔧 管理命令："
echo "  - 查看日志: docker-compose -f docker-compose.dev.yml logs -f backend"
echo "  - 停止服务: docker-compose -f docker-compose.dev.yml down"
echo "  - 重启服务: docker-compose -f docker-compose.dev.yml restart"
echo ""