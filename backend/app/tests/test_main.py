"""
基础API测试
"""
import pytest
from fastapi.testclient import TestClient


def test_root_endpoint(client: TestClient):
    """测试根端点"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert data["message"] == "TrendPublisher API"


def test_health_check(client: TestClient):
    """测试健康检查端点"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data
    assert "version" in data


def test_openapi_docs(client: TestClient):
    """测试API文档端点"""
    response = client.get("/docs")
    assert response.status_code == 200
    
    response = client.get("/redoc")
    assert response.status_code == 200


def test_api_router_exists(client: TestClient):
    """测试API路由存在"""
    # 测试认证端点
    response = client.post("/api/v1/auth/login")
    # 422是因为缺少必要参数，但说明端点存在
    assert response.status_code in [422, 401]
    
    # 测试用户端点（需要认证）
    response = client.get("/api/v1/users/me")
    assert response.status_code == 401  # 未认证


class TestErrorHandling:
    """测试错误处理"""
    
    def test_404_error(self, client: TestClient):
        """测试404错误"""
        response = client.get("/nonexistent-endpoint")
        assert response.status_code == 404
    
    def test_method_not_allowed(self, client: TestClient):
        """测试方法不允许错误"""
        response = client.patch("/")  # 根端点不支持PATCH
        assert response.status_code == 405