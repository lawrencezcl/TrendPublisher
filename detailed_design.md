# AI内容发布平台 - 详细技术设计文档

## 项目概述

### 可行性评估结论
作为产品负责人和技术专家，经过详细分析，本项目**整体可行**，但需要分阶段实施并控制关键风险点。

**高可行性模块**：
- ✅ AI内容生成模块（国内API成熟稳定）
- ✅ 管理后台模块（常规CRUD功能）
- ✅ 基础热点采集（基于官方API和RSS源）

**中等风险模块**：
- ⚠️ 爬虫式热点采集（需强化反爬措施）
- ⚠️ 部分平台发布（优先官方API支持的平台）

**高风险模块（需调整策略）**：
- ❌ 小红书自动发布（建议改为内容准备+人工发布）
- ❌ 微信公众号自动发布（API权限获取困难）

## 系统架构设计

### 整体架构
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   前端管理后台   │    │    API网关      │    │   负载均衡器     │
│   React + Ant   │────│   Kong/Nginx    │────│    Nginx        │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                        核心服务层                                │
├─────────────────┬─────────────────┬─────────────────┬──────────┤
│  热点采集服务    │  AI生成服务     │  内容管理服务    │ 发布服务  │
│  HotspotService │  AIService      │ ContentService  │PublishSvc│
└─────────────────┴─────────────────┴─────────────────┴──────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                        数据层                                   │
├─────────────────┬─────────────────┬─────────────────┬──────────┤
│     MySQL       │     Redis       │   消息队列       │ 文件存储  │
│   主数据存储     │   缓存/会话      │  RabbitMQ       │ OSS/Local│
└─────────────────┴─────────────────┴─────────────────┴──────────┘
```

### 技术栈选型（优化版）

| 层级 | 技术选择 | 理由 | 风险控制 |
|------|----------|------|----------|
| 前端 | React 18 + Ant Design Pro + Vite | 快速开发，组件丰富 | 使用TypeScript增强类型安全 |
| 后端 | Python 3.11 + FastAPI + Pydantic | 异步性能好，API文档自动生成 | 添加输入验证和异常处理 |
| 数据库 | MySQL 8.0 + Redis 7.0 | 成熟稳定，社区支持好 | 主从复制，定期备份 |
| 消息队列 | RabbitMQ + Celery | 任务处理可靠，支持重试 | 死信队列处理失败任务 |
| 容器化 | Docker + Docker Compose | 环境一致性，易于部署 | 多环境配置分离 |
| 监控 | Prometheus + Grafana | 完整的监控解决方案 | 实时告警机制 |

## 详细模块设计

### 1. 热点采集模块

#### 1.1 数据源策略（风险分级）

**低风险数据源（优先实现）**：
```python
# RSS源配置
RSS_SOURCES = {
    "ai_news": [
        "https://www.jiqizhixin.com/rss",  # 机器之心
        "https://www.leiphone.com/category/ai/feed",  # 雷锋网AI
        "https://feed.36kr.com/api/feed?serieId=48"  # 36氪AI
    ],
    "tech_news": [
        "https://www.infoq.cn/feed",  # InfoQ
        "https://sspai.com/feed"  # 少数派
    ]
}

# 官方API源（需申请）
API_SOURCES = {
    "zhihu": {
        "url": "https://api.zhihu.com/topstory/hot-list",
        "auth_required": True,
        "rate_limit": "100/hour"
    },
    "weibo": {
        "url": "https://api.weibo.com/2/trends/hourly.json",
        "auth_required": True,
        "rate_limit": "150/hour"
    }
}
```

**中风险数据源（备用方案）**：
```python
# 爬虫配置（需要强化反爬措施）
CRAWL_SOURCES = {
    "36kr_ai": {
        "url": "https://36kr.com/channel/1051",
        "selector": ".article-item-title",
        "headers": {"User-Agent": "随机UA"},
        "proxy_pool": True,
        "rate_limit": "1req/5s"
    }
}
```

#### 1.2 采集服务设计

```python
# hotspot_service.py
class HotspotCollector:
    def __init__(self):
        self.rss_collector = RSSCollector()
        self.api_collector = APICollector()
        self.crawler = SafeCrawler()
        self.ai_filter = AIContentFilter()
    
    async def collect_all_sources(self):
        """多源并发采集"""
        tasks = [
            self.collect_rss_sources(),
            self.collect_api_sources(),
            self.collect_crawl_sources()  # 可选，根据风险评估决定
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return self.merge_and_deduplicate(results)
    
    def filter_ai_content(self, hotspots):
        """AI内容筛选"""
        ai_keywords = ['AI', '人工智能', '大模型', 'ChatGPT', '文心一言', '通义千问']
        filtered = []
        for hotspot in hotspots:
            if any(keyword in hotspot['title'] for keyword in ai_keywords):
                # 调用AI进行情感分析
                sentiment = self.ai_filter.analyze_sentiment(hotspot['title'])
                if sentiment != 'negative':
                    hotspot['ai_score'] = self.calculate_ai_relevance(hotspot)
                    filtered.append(hotspot)
        return sorted(filtered, key=lambda x: x['ai_score'], reverse=True)
```

#### 1.3 数据库设计

```sql
-- 热点表
CREATE TABLE hotspots (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(500) NOT NULL,
    source VARCHAR(100) NOT NULL,
    source_url VARCHAR(1000),
    hot_value INT DEFAULT 0,
    ai_relevance_score DECIMAL(3,2) DEFAULT 0,
    sentiment ENUM('positive', 'neutral', 'negative') DEFAULT 'neutral',
    tags JSON,
    collect_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status TINYINT DEFAULT 1,
    INDEX idx_collect_time (collect_time),
    INDEX idx_ai_relevance (ai_relevance_score),
    INDEX idx_source (source)
);

-- 热点内容详情表
CREATE TABLE hotspot_details (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    hotspot_id BIGINT NOT NULL,
    content TEXT,
    summary VARCHAR(1000),
    keywords JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (hotspot_id) REFERENCES hotspots(id)
);
```

### 2. AI内容生成模块

#### 2.1 AI服务抽象层

```python
# ai_service.py
from abc import ABC, abstractmethod

class AIProvider(ABC):
    @abstractmethod
    async def generate_text(self, prompt: str, **kwargs) -> str:
        pass
    
    @abstractmethod
    async def generate_image(self, prompt: str, **kwargs) -> str:
        pass

class QwenProvider(AIProvider):
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.client = AsyncClient()
    
    async def generate_text(self, prompt: str, max_tokens=2000, **kwargs):
        url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        data = {
            "model": "qwen-plus",
            "input": {"prompt": prompt},
            "parameters": {"max_tokens": max_tokens}
        }
        async with self.client.post(url, json=data, headers=headers) as response:
            result = await response.json()
            return result["output"]["text"]

class AIContentGenerator:
    def __init__(self):
        self.providers = {
            "qwen": QwenProvider(os.getenv("QWEN_API_KEY")),
            "doubao": DoubaoProvider(os.getenv("DOUBAO_API_KEY"))
        }
        self.usage_tracker = UsageTracker()
    
    async def generate_content(self, hotspot_id: int, content_type: str, 
                              provider: str = "qwen", style: str = "professional"):
        """生成内容的统一接口"""
        # 获取热点信息
        hotspot = await self.get_hotspot(hotspot_id)
        
        # 构建提示词
        prompt = self.build_prompt(hotspot, content_type, style)
        
        # 生成内容
        provider_instance = self.providers[provider]
        content = await provider_instance.generate_text(prompt)
        
        # 记录使用情况
        await self.usage_tracker.record(provider, content_type, len(content))
        
        # 内容安全检查
        if await self.content_safety_check(content):
            return await self.save_generated_content(hotspot_id, content, content_type)
        else:
            raise ContentSafetyError("生成的内容未通过安全检查")
```

#### 2.2 内容模板系统

```python
# content_templates.py
CONTENT_TEMPLATES = {
    "short_article": {
        "xiaohongshu": """
基于热点：{hotspot_title}

请写一篇适合小红书的短文案（200-300字）：
1. 开头要有吸引力，可以用emoji
2. 内容要通俗易懂，适合大众阅读
3. 结尾要有互动话题
4. 自然融入相关话题标签

风格：{style}
""",
        "douyin": """
基于热点：{hotspot_title}

请写一篇适合抖音的短视频文案（150-250字）：
1. 开头要快速抓住注意力
2. 内容要有节奏感，适合朗读
3. 结尾要有悬念或呼吁行动
4. 整体风格要生动有趣

风格：{style}
"""
    },
    "long_article": {
        "wechat": """
基于热点：{hotspot_title}

请写一篇适合微信公众号的深度文章（1000-1500字）：
1. 标题要有吸引力和专业性
2. 开头要简明扼要介绍背景
3. 正文要有逻辑层次，深入分析
4. 结尾要有总结和展望
5. 语言要专业但不失可读性

风格：{style}
文章结构：
- 引言（背景介绍）
- 核心分析（技术/商业影响）
- 案例分享
- 未来展望
- 总结
"""
    }
}
```

#### 2.3 成本控制机制

```python
# cost_controller.py
class CostController:
    def __init__(self):
        self.daily_limits = {
            "text_generation": {"count": 200, "tokens": 500000},
            "image_generation": {"count": 100},
            "video_generation": {"count": 20}  # 严格控制视频生成
        }
        self.redis_client = redis.Redis()
    
    async def check_usage_limit(self, operation_type: str, estimated_cost: dict):
        """检查是否超出使用限制"""
        today = datetime.now().strftime("%Y-%m-%d")
        usage_key = f"usage:{operation_type}:{today}"
        
        current_usage = self.redis_client.hgetall(usage_key)
        
        for metric, limit in self.daily_limits[operation_type].items():
            current = int(current_usage.get(metric, 0))
            if current + estimated_cost.get(metric, 0) > limit:
                raise UsageLimitExceededError(f"{operation_type}的{metric}已达到今日上限")
        
        return True
    
    async def record_usage(self, operation_type: str, actual_cost: dict):
        """记录实际使用量"""
        today = datetime.now().strftime("%Y-%m-%d")
        usage_key = f"usage:{operation_type}:{today}"
        
        for metric, value in actual_cost.items():
            self.redis_client.hincrby(usage_key, metric, value)
        
        # 设置过期时间为明天
        tomorrow = datetime.now() + timedelta(days=1)
        self.redis_client.expireat(usage_key, tomorrow)
```

### 3. 多平台分发模块

#### 3.1 发布适配器模式

```python
# publisher_service.py
class PublisherAdapter(ABC):
    @abstractmethod
    async def publish(self, content: dict) -> dict:
        pass
    
    @abstractmethod
    def format_content(self, content: dict) -> dict:
        pass

class ToutiaoPublisher(PublisherAdapter):
    """头条号发布适配器（有官方API）"""
    def __init__(self, access_token: str):
        self.access_token = access_token
    
    def format_content(self, content: dict) -> dict:
        return {
            "title": content["title"],
            "content": content["text"],
            "cover": content.get("images", [None])[0],
            "category": "科技"
        }
    
    async def publish(self, content: dict) -> dict:
        formatted = self.format_content(content)
        url = "https://mp.toutiao.com/mp/agw/article_api/publish/"
        headers = {"Authorization": f"Bearer {self.access_token}"}
        
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=formatted, headers=headers) as response:
                result = await response.json()
                return {
                    "platform": "toutiao",
                    "success": result.get("err_no") == 0,
                    "message": result.get("err_msg"),
                    "url": result.get("data", {}).get("url")
                }

class ContentPublisher:
    def __init__(self):
        self.publishers = {
            "toutiao": ToutiaoPublisher(os.getenv("TOUTIAO_TOKEN")),
            "bilibili": BilibiliPublisher(os.getenv("BILIBILI_TOKEN")),
            # 小红书和微信公众号暂时不自动发布，生成内容供人工发布
        }
    
    async def publish_to_platforms(self, content_id: int, platform_ids: list, 
                                  publish_time: datetime = None):
        """多平台发布"""
        content = await self.get_content(content_id)
        results = []
        
        for platform_id in platform_ids:
            platform_name = self.get_platform_name(platform_id)
            
            if platform_name in self.publishers:
                # 自动发布
                if publish_time and publish_time > datetime.now():
                    # 延时发布
                    task = publish_delayed.apply_async(
                        args=[content_id, platform_name],
                        eta=publish_time
                    )
                    results.append({
                        "platform": platform_name,
                        "status": "scheduled",
                        "task_id": task.id
                    })
                else:
                    # 立即发布
                    result = await self.publishers[platform_name].publish(content)
                    results.append(result)
            else:
                # 生成适配内容，供人工发布
                formatted_content = await self.format_for_manual_publish(
                    content, platform_name
                )
                results.append({
                    "platform": platform_name,
                    "status": "prepared",
                    "formatted_content": formatted_content
                })
        
        # 保存发布记录
        await self.save_publish_records(content_id, results)
        return results
```

#### 3.2 内容格式适配

```python
# content_formatter.py
class ContentFormatter:
    """内容格式适配器"""
    
    def format_for_xiaohongshu(self, content: dict) -> dict:
        """小红书格式适配"""
        return {
            "title": content["title"] + " ✨",
            "content": self.add_xiaohongshu_tags(content["text"]),
            "images": self.resize_images(content["images"], "1080x1080"),
            "tags": ["#AI热点", "#人工智能", "#科技前沿"],
            "publish_guide": "请手动复制内容到小红书发布，注意添加话题标签"
        }
    
    def format_for_wechat(self, content: dict) -> dict:
        """微信公众号格式适配"""
        return {
            "title": content["title"],
            "author": "AI热点观察",
            "content": self.format_wechat_content(content["text"]),
            "cover_image": self.resize_images(content["images"], "900x500")[0],
            "summary": content.get("summary", ""),
            "publish_guide": "请登录微信公众号后台，使用以上内容创建图文消息"
        }
    
    def add_xiaohongshu_tags(self, text: str) -> str:
        """为小红书内容添加话题标签"""
        # 智能识别可以加标签的关键词
        keywords_to_tags = {
            "人工智能": "#人工智能",
            "大模型": "#大模型",
            "ChatGPT": "#ChatGPT",
            "AI应用": "#AI应用"
        }
        
        for keyword, tag in keywords_to_tags.items():
            if keyword in text and tag not in text:
                text = text.replace(keyword, f"{keyword}{tag}", 1)
        
        return text
```

### 4. 管理后台模块

#### 4.1 后台API设计

```python
# admin_api.py
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer

router = APIRouter(prefix="/admin", tags=["管理后台"])
security = HTTPBearer()

@router.get("/hotspots")
async def get_hotspots(
    page: int = 1,
    page_size: int = 20,
    source: str = None,
    ai_related: bool = None,
    start_date: datetime = None,
    end_date: datetime = None,
    current_user: dict = Depends(get_current_user)
):
    """获取热点列表"""
    filters = {}
    if source:
        filters["source"] = source
    if ai_related is not None:
        filters["ai_relevance_score__gt"] = 0.5 if ai_related else 0
    if start_date:
        filters["collect_time__gte"] = start_date
    if end_date:
        filters["collect_time__lte"] = end_date
    
    hotspots = await HotspotService.get_paginated(
        page=page, 
        page_size=page_size, 
        filters=filters
    )
    
    return {
        "data": hotspots.items,
        "total": hotspots.total,
        "page": page,
        "page_size": page_size
    }

@router.post("/content/generate")
async def generate_content(
    request: ContentGenerateRequest,
    current_user: dict = Depends(get_current_user)
):
    """生成AI内容"""
    try:
        # 检查使用限制
        await CostController().check_usage_limit(
            "text_generation", 
            {"count": 1, "tokens": 2000}
        )
        
        # 生成内容
        content = await AIContentGenerator().generate_content(
            hotspot_id=request.hotspot_id,
            content_type=request.content_type,
            provider=request.provider,
            style=request.style
        )
        
        return {"success": True, "data": content}
        
    except UsageLimitExceededError as e:
        raise HTTPException(status_code=429, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/content/publish")
async def publish_content(
    content_id: int,
    platform_ids: list[int],
    publish_time: datetime = None,
    current_user: dict = Depends(get_current_user)
):
    """发布内容到多平台"""
    try:
        results = await ContentPublisher().publish_to_platforms(
            content_id=content_id,
            platform_ids=platform_ids,
            publish_time=publish_time
        )
        return {"success": True, "data": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analytics/usage")
async def get_usage_analytics(
    date_range: int = 7,
    current_user: dict = Depends(get_current_user)
):
    """获取使用分析数据"""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=date_range)
    
    analytics = await AnalyticsService.get_usage_stats(
        start_date=start_date,
        end_date=end_date
    )
    
    return {"success": True, "data": analytics}
```

#### 4.2 前端页面设计

```typescript
// src/pages/Hotspots/index.tsx
import React, { useState, useEffect } from 'react';
import { Table, Button, Space, Select, DatePicker, message } from 'antd';
import { PageContainer } from '@ant-design/pro-layout';
import { getHotspots, generateContent } from '@/services/api';

const HotspotsPage: React.FC = () => {
  const [hotspots, setHotspots] = useState([]);
  const [loading, setLoading] = useState(false);
  const [pagination, setPagination] = useState({ current: 1, pageSize: 20, total: 0 });
  const [filters, setFilters] = useState({});

  const columns = [
    {
      title: '热点标题',
      dataIndex: 'title',
      key: 'title',
      width: '40%',
      ellipsis: true,
    },
    {
      title: '来源',
      dataIndex: 'source',
      key: 'source',
      width: '10%',
    },
    {
      title: 'AI相关度',
      dataIndex: 'ai_relevance_score',
      key: 'ai_relevance_score',
      width: '10%',
      render: (score: number) => `${(score * 100).toFixed(0)}%`,
    },
    {
      title: '热度值',
      dataIndex: 'hot_value',
      key: 'hot_value',
      width: '10%',
    },
    {
      title: '采集时间',
      dataIndex: 'collect_time',
      key: 'collect_time',
      width: '15%',
      render: (time: string) => new Date(time).toLocaleString(),
    },
    {
      title: '操作',
      key: 'action',
      width: '15%',
      render: (_, record) => (
        <Space>
          <Button size="small" onClick={() => handleGenerate(record.id)}>生成内容</Button>
          <Button size="small" type="link">查看详情</Button>
        </Space>
      ),
    },
  ];

  const handleGenerate = async (hotspotId: number) => {
    try {
      setLoading(true);
      const result = await generateContent({
        hotspot_id: hotspotId,
        content_type: 'short',
        provider: 'qwen',
        style: 'professional'
      });
      message.success('内容生成成功');
      // 跳转到内容编辑页面
      history.push(`/content/edit/${result.data.id}`);
    } catch (error) {
      message.error('生成失败：' + error.message);
    } finally {
      setLoading(false);
    }
  };

  const fetchHotspots = async () => {
    try {
      setLoading(true);
      const response = await getHotspots({
        page: pagination.current,
        page_size: pagination.pageSize,
        ...filters
      });
      setHotspots(response.data);
      setPagination(prev => ({ ...prev, total: response.total }));
    } catch (error) {
      message.error('获取热点失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchHotspots();
  }, [pagination.current, pagination.pageSize, filters]);

  return (
    <PageContainer
      title="热点管理"
      extra={[
        <Button key="refresh" onClick={fetchHotspots}>刷新</Button>,
        <Button key="collect" type="primary" onClick={() => {}}>立即采集</Button>,
      ]}
    >
      <Table
        columns={columns}
        dataSource={hotspots}
        loading={loading}
        pagination={{
          ...pagination,
          showSizeChanger: true,
          showQuickJumper: true,
          showTotal: (total) => `共 ${total} 条`,
        }}
        onChange={(page) => setPagination(prev => ({ ...prev, ...page }))}
      />
    </PageContainer>
  );
};

export default HotspotsPage;
```

## 安全设计

### 5.1 API安全

```python
# security.py
from jose import JWTError, jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta

class SecurityManager:
    def __init__(self):
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        self.secret_key = os.getenv("JWT_SECRET_KEY")
        self.algorithm = "HS256"
        self.access_token_expire_minutes = 60 * 24 * 7  # 7天
    
    def hash_password(self, password: str) -> str:
        return self.pwd_context.hash(password)
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return self.pwd_context.verify(plain_password, hashed_password)
    
    def create_access_token(self, data: dict) -> str:
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def verify_token(self, token: str) -> dict:
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except JWTError:
            raise HTTPException(status_code=401, detail="Invalid token")

# 内容安全检查
class ContentSafetyChecker:
    def __init__(self):
        self.aliyun_client = AliYunContentSecurityClient()
    
    async def check_text_safety(self, content: str) -> dict:
        """文本安全检查"""
        try:
            result = await self.aliyun_client.scan_text(content)
            return {
                "safe": result["suggestion"] == "pass",
                "suggestion": result["suggestion"],
                "risk_words": result.get("details", [])
            }
        except Exception as e:
            # 如果检查服务异常，默认通过但记录日志
            logger.warning(f"Content safety check failed: {e}")
            return {"safe": True, "suggestion": "pass", "risk_words": []}
    
    async def check_image_safety(self, image_url: str) -> dict:
        """图片安全检查"""
        try:
            result = await self.aliyun_client.scan_image(image_url)
            return {
                "safe": result["suggestion"] == "pass",
                "suggestion": result["suggestion"],
                "risk_labels": result.get("details", [])
            }
        except Exception as e:
            logger.warning(f"Image safety check failed: {e}")
            return {"safe": True, "suggestion": "pass", "risk_labels": []}
```

### 5.2 配置管理

```python
# config.py
from pydantic import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # 数据库配置
    mysql_host: str = "localhost"
    mysql_port: int = 3306
    mysql_user: str = "root"
    mysql_password: str
    mysql_database: str = "content_platform"
    
    # Redis配置
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_password: Optional[str] = None
    
    # AI API配置（加密存储）
    qwen_api_key: str
    doubao_api_key: str
    wanx_api_key: str
    
    # 平台API配置
    toutiao_access_token: Optional[str] = None
    bilibili_access_token: Optional[str] = None
    
    # 安全配置
    jwt_secret_key: str
    encrypt_key: str  # 用于加密敏感信息
    
    # 系统配置
    debug: bool = False
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()

# 敏感信息加密存储
from cryptography.fernet import Fernet

class SecureConfig:
    def __init__(self):
        self.cipher = Fernet(settings.encrypt_key.encode())
    
    def encrypt_api_key(self, api_key: str) -> str:
        return self.cipher.encrypt(api_key.encode()).decode()
    
    def decrypt_api_key(self, encrypted_key: str) -> str:
        return self.cipher.decrypt(encrypted_key.encode()).decode()
```

## 监控与运维

### 6.1 日志系统

```python
# logging_config.py
import logging
from pythonjsonlogger import jsonlogger

def setup_logging():
    # 创建JSON格式的日志记录器
    logHandler = logging.StreamHandler()
    formatter = jsonlogger.JsonFormatter()
    logHandler.setFormatter(formatter)
    
    # 配置不同级别的日志
    logging.basicConfig(
        level=logging.INFO,
        handlers=[logHandler]
    )
    
    # 业务日志记录器
    business_logger = logging.getLogger("business")
    
    # API调用日志记录器
    api_logger = logging.getLogger("api_calls")
    
    return business_logger, api_logger

# 使用装饰器记录API调用
def log_api_call(api_name: str):
    def decorator(func):
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = await func(*args, **kwargs)
                duration = time.time() - start_time
                api_logger.info({
                    "api_name": api_name,
                    "duration": duration,
                    "status": "success",
                    "timestamp": datetime.now().isoformat()
                })
                return result
            except Exception as e:
                duration = time.time() - start_time
                api_logger.error({
                    "api_name": api_name,
                    "duration": duration,
                    "status": "error",
                    "error": str(e),
                    "timestamp": datetime.now().isoformat()
                })
                raise
        return wrapper
    return decorator
```

### 6.2 健康检查

```python
# health_check.py
from fastapi import APIRouter
import asyncio

health_router = APIRouter()

@health_router.get("/health")
async def health_check():
    """系统健康检查"""
    checks = {
        "database": await check_database(),
        "redis": await check_redis(),
        "ai_apis": await check_ai_apis(),
        "message_queue": await check_rabbitmq()
    }
    
    all_healthy = all(checks.values())
    
    return {
        "status": "healthy" if all_healthy else "unhealthy",
        "checks": checks,
        "timestamp": datetime.now().isoformat()
    }

async def check_database() -> bool:
    try:
        async with get_db_connection() as conn:
            await conn.execute("SELECT 1")
        return True
    except Exception:
        return False

async def check_redis() -> bool:
    try:
        redis_client = get_redis_client()
        await redis_client.ping()
        return True
    except Exception:
        return False

async def check_ai_apis() -> bool:
    try:
        # 简单的API连通性检查
        qwen_client = QwenProvider(settings.qwen_api_key)
        await qwen_client.generate_text("test", max_tokens=10)
        return True
    except Exception:
        return False
```

## 部署配置

### 7.1 Docker配置

```dockerfile
# backend/Dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# 安装Python依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 创建非root用户
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```dockerfile
# frontend/Dockerfile
FROM node:18-alpine as builder

WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production

COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

### 7.2 环境配置文件

```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf
      - ./nginx/ssl:/etc/nginx/ssl
    depends_on:
      - frontend
      - backend

  frontend:
    build: ./frontend
    restart: unless-stopped

  backend:
    build: ./backend
    restart: unless-stopped
    environment:
      - ENVIRONMENT=production
      - MYSQL_HOST=mysql
      - REDIS_HOST=redis
      - RABBITMQ_HOST=rabbitmq
    depends_on:
      - mysql
      - redis
      - rabbitmq
    volumes:
      - ./logs:/app/logs

  celery_worker:
    build: ./backend
    command: celery -A tasks worker --loglevel=info --concurrency=4
    restart: unless-stopped
    environment:
      - ENVIRONMENT=production
      - MYSQL_HOST=mysql
      - REDIS_HOST=redis
      - RABBITMQ_HOST=rabbitmq
    depends_on:
      - backend
      - rabbitmq
    volumes:
      - ./logs:/app/logs

  celery_beat:
    build: ./backend
    command: celery -A tasks beat --loglevel=info
    restart: unless-stopped
    environment:
      - ENVIRONMENT=production
      - MYSQL_HOST=mysql
      - REDIS_HOST=redis
      - RABBITMQ_HOST=rabbitmq
    depends_on:
      - celery_worker
    volumes:
      - ./logs:/app/logs

  mysql:
    image: mysql:8.0
    restart: unless-stopped
    environment:
      - MYSQL_ROOT_PASSWORD=${MYSQL_ROOT_PASSWORD}
      - MYSQL_DATABASE=content_platform
    volumes:
      - mysql_data:/var/lib/mysql
      - ./mysql/init.sql:/docker-entrypoint-initdb.d/init.sql
    command: --default-authentication-plugin=mysql_native_password

  redis:
    image: redis:7.0-alpine
    restart: unless-stopped
    volumes:
      - redis_data:/data
    command: redis-server --appendonly yes

  rabbitmq:
    image: rabbitmq:3.12-management-alpine
    restart: unless-stopped
    environment:
      - RABBITMQ_DEFAULT_USER=${RABBITMQ_USER}
      - RABBITMQ_DEFAULT_PASS=${RABBITMQ_PASSWORD}
    volumes:
      - rabbitmq_data:/var/lib/rabbitmq

volumes:
  mysql_data:
  redis_data:
  rabbitmq_data:

networks:
  default:
    driver: bridge
```

## 总结

本详细设计文档基于对原PRD的深入分析，提供了一个可实施的技术方案。主要特点：

1. **风险控制**：识别并规避了高风险功能，优先实现低风险模块
2. **可扩展性**：采用模块化设计，便于后续功能扩展
3. **成本控制**：内置使用限制和监控机制
4. **安全合规**：完整的安全检查和内容审核流程
5. **运维友好**：完善的监控、日志和部署方案

建议分3个阶段实施：
- **阶段1**：基础平台（热点采集+AI生成+后台管理）
- **阶段2**：发布功能（官方API支持的平台）
- **阶段3**：优化扩展（监控分析、更多平台支持）