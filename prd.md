# 基于国内API+无GPU服务器的内容发布平台（MVP）：需求细节与实现方案

## 一、核心需求细节拆解
### （一）业务核心目标
快速搭建“**热点采集→AI创作→多平台分发**”闭环，聚焦AI领域内容，无需本地GPU算力，全依赖国内大模型API，验证“热点追更+自动化创作”的业务可行性。


### （二）功能需求细化（4大核心模块）
#### 1. 热点采集模块（核心诉求：1小时更新+AI领域精准筛选）
| 需求点                | 具体说明                                                                 |
|-----------------------|--------------------------------------------------------------------------|
| 数据源范围            | 仅国内平台，优先官方API（避免反爬风险）：<br>- 综合热点：微博热搜、知乎热榜、头条热榜、抖音热点榜<br>- 垂直AI源：36氪「AI前沿」、虎嗅「科技·AI」、澎湃新闻「AI频道」、量子位 |
| 更新频率              | 固定1小时/次，支持手动触发“立即更新”（应对突发热点）                     |
| 筛选规则              | - 关键词筛选：强制包含“AI”“大模型”“生成式AI”“ChatGLM”“文心一言”等AI相关词<br>- 排除规则：过滤“娱乐八卦”“社会负面”（调用通义千问情感分析API，负面得分>0.7则排除）<br>- 热度排序：按“互动量（点赞+评论+转发）×0.8 + 曝光量×0.2”计算热度值，降序展示 |
| 热点展示信息          | 热点标题、来源平台、采集时间、热度值、相关原文链接、AI领域标签（如“AI应用”“大模型评测”） |
| 热点操作              | 支持“收藏热点”“基于此热点创作”“查看历史相似热点”                         |

#### 2. AI内容生成模块（核心诉求：全API调用+国内模型+基础编辑）
| 需求点                | 具体说明                                                                 |
|-----------------------|--------------------------------------------------------------------------|
| 文本生成（核心）      | - 模型选择：通义千问（Qwen-Plus）、豆包（企业版API）<br>- 生成场景：<br>  1. 标题：输入热点关键词，生成5个备选标题（适配不同平台，如小红书标题带emoji，头条标题带悬念）<br>  2. 正文：支持“短文案”（抖音/小红书，150-300字）、“长文案”（公众号/头条，800-1500字），可指定“风格”（专业解读/通俗科普/案例分析）<br>- 编辑功能：在线富文本编辑器（支持加粗、换行、插入图片），可修改AI生成内容 |
| 文生图                | - 模型选择：通义万相（WanX-V1）、豆包智能绘图<br>- 生成参数：支持尺寸（小红书1000×1000、公众号封面900×500）、风格（科技风、扁平风、手绘风）、参考图上传（基于热点相关图片生成相似风格）<br>- 操作：生成3张备选图，支持“重新生成”“选择使用” |
| 文生视频              | - 模型选择：通义万相视频版（15-60秒）、火山引擎视频生成API（优先选支持文本直接生成的）<br>- 生成参数：分辨率720P（适配多数平台）、帧率24fps、风格（科技动态、图文转视频）<br>- 限制：因API调用成本较高，MVP阶段仅支持“文本→短视频”（15-30秒），不支持复杂剪辑 |
| 合规检测              | - 敏感词检测：调用阿里云内容安全API，检测文本/图片中的违规内容（政治、色情、暴力）<br>- 合规提示：检测不通过时，标注违规位置并提示修改方向（如“请删除‘敏感词XX’”） |

#### 3. 多平台分发模块（核心诉求：自动适配+批量发布）
| 需求点                | 具体说明                                                                 |
|-----------------------|--------------------------------------------------------------------------|
| 支持平台              | 聚焦国内主流内容平台，优先对接“有官方API或成熟第三方工具”的平台：<br>- 图文类：微信公众号、小红书、今日头条<br>- 视频类：抖音、B站（仅发布短视频） |
| 格式自动适配          | - 图文适配：<br>  1. 小红书：封面图1000×1000，正文带话题标签（自动生成#AI热点 #生成式AI）<br>  2. 公众号：封面图900×500，正文段落间距调整，自动添加“原创声明”<br>- 视频适配：<br>  1. 抖音：视频比例9:16，自动添加字幕（提取文本内容生成）<br>  2. B站：视频比例16:9，自动生成标题（带“【AI热点】”前缀） |
| 发布控制              | - 发布方式：立即发布、定时发布（支持选择“最佳时段”，如抖音19:00-21:00，公众号20:00）<br>- 批量操作：支持“选择多个平台”同时发布同一内容（如小红书+头条同步发图文）<br>- 发布记录：记录“发布平台、发布时间、状态（成功/失败）、失败原因（如“公众号token过期”）” |

#### 4. 管理后台模块（核心诉求：可视化操作+简单易用）
| 需求点                | 具体说明                                                                 |
|-----------------------|--------------------------------------------------------------------------|
| 用户权限              | - 仅支持“管理员”单角色（MVP阶段简化），账号密码登录（密码哈希存储，不明文）<br>- 登录态保持：7天自动过期，支持手动退出 |
| 热点管理              | - 热点列表：展示所有采集的热点，支持“按来源筛选”“按热度排序”“搜索关键词”<br>- 收藏管理：查看“已收藏热点”，支持取消收藏 |
| 创作管理              | - 草稿箱：保存未完成的AI生成内容（文本+图片+视频），保留30天<br>- 已创作内容：查看“已生成/已编辑”的内容，支持“继续编辑”“删除”“基于此内容重新生成” |
| 分发管理              | - 发布队列：查看“待发布”内容（按发布时间排序），支持“取消发布”<br>- 发布记录：按“时间范围”筛选，查看历史发布结果，失败时支持“重新发布” |
| 系统设置              | - API密钥管理：加密存储通义千问、豆包、各平台API密钥（支持修改、测试连接）<br>- 热点设置：修改“更新频率”“AI关键词筛选列表”<br>- 日志查看：查看系统操作日志（如“2024-10-01 10:00 采集微博热搜成功”） |

### （三）非功能需求
1. **稳定性**：API调用失败时自动重试（最多3次，间隔5秒），重试失败则记录日志并提示管理员；
2. **响应速度**：管理后台页面加载时间<2秒，热点采集/AI生成结果返回时间<10秒（文本）、<30秒（图片）、<5分钟（视频）；
3. **安全性**：API密钥存储在服务器环境变量（不写代码），用户密码用BCrypt哈希加密，禁止明文传输；
4. **可扩展性**：预留“新增数据源”“新增发布平台”的接口，后续无需重构核心代码即可扩展。


## 二、实现方案细节（无GPU，全API调用）
### （一）技术栈选型（优先“轻量+快速开发”）
| 模块         | 技术选型                                                                 | 选型理由                                                                 |
|--------------|--------------------------------------------------------------------------|--------------------------------------------------------------------------|
| 前端         | React + Ant Design Pro + Umi 4                                          | Ant Design Pro提供现成的表格、表单组件，Umi支持快速路由配置，开发效率高   |
| 后端         | Python 3.10 + FastAPI + Pydantic                                         | FastAPI异步性能好，适合频繁调用AI API；Pydantic自动做参数校验，减少bug   |
| 数据库       | MySQL 8.0（主数据） + Redis 7.0（缓存）                                  | MySQL存热点、创作内容、发布记录；Redis缓存1小时内热点数据、API请求结果，减少重复查询 |
| 异步任务     | Celery + RabbitMQ                                                        | 处理“AI生成内容”“多平台发布”等耗时任务，避免前端等待；RabbitMQ作为消息队列，确保任务不丢失 |
| 工具依赖     | - 网络请求：Requests（简单API调用）、Aiohttp（异步请求）<br>- 数据解析：BeautifulSoup4（爬取无API的平台）<br>- 内容处理：Pillow（图片尺寸调整）、python-dotenv（环境变量管理）<br>- 反爬：快代理（国内IP池，避免爬取时IP被封） | 均为Python生态成熟工具，文档丰富，问题易解决                             |
| 服务器环境   | Ubuntu 22.04 LTS + Docker + Docker Compose                              | Docker打包所有服务，避免环境依赖问题；Docker Compose一键启动所有组件，部署快 |

### （二）核心模块实现细节
#### 1. 热点采集模块（Python + FastAPI + Redis）
##### （1）数据源对接方式（分“有API”和“无API”两类）
| 数据源       | 对接方式                                                                 | 关键代码片段（示例：微博热搜API）                                                                 |
|--------------|--------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------|
| 微博热搜     | 调用微博开放平台“热搜列表API”（需申请开发者账号，获取AppKey、AppSecret） | ```python<br>import requests<br>def get_weibo_hot():<br>    url = "https://api.weibo.com/2/guest/topic/hot.json"<br>    params = {"access_token": "你的微博guest token"}<br>    res = requests.get(url, params=params).json()<br>    return [{"title": item["topic_name"], "hot_value": item["heat"]} for item in res["data"]["list"]]<br>``` |
| 知乎热榜     | 调用知乎开放平台“热榜API”                                               | 类似微博，需申请知乎开发者权限，参数含“category=3”（科技类），筛选AI相关内容                     |
| 36氪AI板块   | 无官方API，用“Python + BeautifulSoup4 + 国内IP池”爬取                   | ```python<br>from bs4 import BeautifulSoup<br>import requests<br>from fake_useragent import UserAgent<br>def get_36kr_ai():<br>    url = "https://36kr.com/column/1000851"<br>    headers = {"User-Agent": UserAgent().random}<br>    proxies = {"http": "http://快代理IP:端口"}<br>    res = requests.get(url, headers=headers, proxies=proxies)<br>    soup = BeautifulSoup(res.text, "lxml")<br>    return [{"title": a.text, "url": a["href"]} for a in soup.select(".article-item-title a")]<br>``` |

##### （2）热点筛选与存储
1. **筛选逻辑**：
   - 关键词匹配：用`fnmatch`或正则表达式，筛选标题含“AI”“大模型”等词的热点；
   - 情感过滤：调用通义千问API判断热点情感倾向，示例：
     ```python
     def filter_negative_hot(hot_title):
         url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
         headers = {"Authorization": "Bearer 你的通义千问API密钥"}
         data = {
             "model": "qwen-plus",
             "input": {"prompt": f"判断‘{hot_title}’的情感倾向，仅返回‘正面’‘中性’‘负面’"}
         }
         res = requests.post(url, json=data).json()
         return res["output"]["text"] != "负面"
     ```
2. **存储设计**：
   - MySQL表结构（`hotspot`表）：
     | 字段名        | 类型         | 说明                     |
     |---------------|--------------|--------------------------|
     | id            | INT          | 主键（自增）             |
     | title         | VARCHAR(255) | 热点标题                 |
     | source        | VARCHAR(50)  | 来源平台（如“微博”“36氪”）|
     | hot_value     | INT          | 热度值                   |
     | collect_time  | DATETIME     | 采集时间                 |
     | is_ai_related | TINYINT      | 是否AI相关（1=是，0=否） |
     | status        | TINYINT      | 状态（1=有效，0=过期）   |
   - Redis缓存：将“1小时内的AI相关热点”存入Redis，键为`hotspot:ai:last_hour`，值为JSON格式，过期时间1小时，减少MySQL查询压力。

##### （3）定时采集
用Celery定时任务，每1小时执行一次采集脚本：
```python
from celery import Celery
from celery.schedules import crontab

celery_app = Celery("hotspot_task", broker="amqp://guest:guest@rabbitmq:5672//")

@celery_app.task
def collect_all_hotspots():
    # 1. 调用各数据源采集函数
    weibo_hot = get_weibo_hot()
    zhihu_hot = get_zhihu_hot()
    kr36_hot = get_36kr_ai()
    # 2. 筛选AI相关热点
    ai_hotspots = [hot for hot in weibo_hot + zhihu_hot + kr36_hot if is_ai_related(hot["title"])]
    # 3. 存入MySQL和Redis
    save_to_mysql(ai_hotspots)
    save_to_redis(ai_hotspots)

# 定时任务：每小时执行一次
celery_app.conf.beat_schedule = {
    "collect-hotspot-every-hour": {
        "task": "tasks.collect_all_hotspots",
        "schedule": crontab(minute=0, hour="*"),
    }
}
```

#### 2. AI内容生成模块（FastAPI + 国内AI API）
##### （1）文本生成（对接通义千问+豆包）
- 接口设计（FastAPI）：
  ```python
  from fastapi import APIRouter, Query
  from pydantic import BaseModel

  router = APIRouter(prefix="/ai/text")

  class TextGenerateRequest(BaseModel):
      hotspot_title: str  # 基于的热点标题
      content_type: str = Query(..., enum=["short", "long"])  # 短文案/长文案
      model: str = Query(..., enum=["qwen", "doubao"])  # 模型选择
      style: str = Query(..., enum=["professional", "popular", "case"])  # 风格

  @router.post("/generate")
  async def generate_text(req: TextGenerateRequest):
      if req.model == "qwen":
          # 调用通义千问API
          url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
          headers = {"Authorization": "Bearer 你的通义千问密钥"}
          prompt = f"基于热点‘{req.hotspot_title}’，写一篇{req.style}风格的{req.content_type}文案：{req.content_type=='short'?'150-300字':'800-1500字'}"
          data = {"model": "qwen-plus", "input": {"prompt": prompt}}
          res = requests.post(url, json=data).json()
          return {"title": res["output"]["text"].split("\n")[0], "content": res["output"]["text"]}
      elif req.model == "doubao":
          # 调用豆包API（需申请企业版，获取API密钥）
          url = "https://api.doubao.com/v1/chat/completions"
          headers = {"Authorization": "Bearer 你的豆包密钥"}
          data = {
              "model": "doubao-pro",
              "messages": [{"role": "user", "content": prompt}]
          }
          res = requests.post(url, json=data).json()
          return {"title": res["choices"][0]["message"]["content"].split("\n")[0], "content": res["choices"][0]["message"]["content"]}
  ```

##### （2）文生图（对接通义万相）
- 接口设计：
  ```python
  @router.post("/image/generate")
  async def generate_image(
      prompt: str = Query(...),  # 生成提示词（如“AI大模型工作原理，科技风，蓝色为主色调”）
      size: str = Query(..., enum=["1000x1000", "900x500", "1920x1080"]),  # 尺寸
      style: str = Query(..., enum=["tech", "flat", "handdrawn"])  # 风格
  ):
      url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text2image/image-synthesis"
      headers = {"Authorization": "Bearer 你的通义万相密钥"}
      data = {
          "model": "wanx-v1",
          "input": {"prompt": prompt + f"，风格：{style}"},
          "parameters": {"size": size, "n": 3}  # 生成3张备选图
      }
      res = requests.post(url, json=data).json()
      # 返回图片URL（通义万相返回临时URL，需下载后存OSS）
      return {"image_urls": [item["url"] for item in res["output"]["images"]]}
  ```

##### （3）文生视频（对接通义万相视频版）
- 接口设计（注意：视频生成耗时较长，用Celery异步处理）：
  ```python
  @celery_app.task
  def generate_video_task(prompt: str, duration: int = 30):
      url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/video-generation/generation"
      headers = {"Authorization": "Bearer 你的通义万相视频密钥"}
      data = {
          "model": "wanx-video-v1",
          "input": {"prompt": prompt},
          "parameters": {"duration": duration, "resolution": "720p"}
      }
      # 通义万相视频生成是异步任务，需轮询获取结果
      res = requests.post(url, json=data).json()
      task_id = res["output"]["task_id"]
      # 轮询任务状态
      while True:
          status_res = requests.get(f"https://dashscope.aliyuncs.com/api/v1/services/aigc/video-generation/tasks/{task_id}", headers=headers).json()
          if status_res["output"]["task_status"] == "SUCCEEDED":
              return {"video_url": status_res["output"]["video_url"]}
          elif status_res["output"]["task_status"] == "FAILED":
              raise Exception("视频生成失败")
          time.sleep(10)  # 每10秒查一次

  # FastAPI接口：提交视频生成任务
  @router.post("/video/generate")
  async def generate_video(prompt: str, duration: int = Query(..., ge=15, le=60)):
      task = generate_video_task.delay(prompt, duration)
      return {"task_id": task.id, "status": "pending"}

  # 查看视频生成状态
  @router.get("/video/status/{task_id}")
  async def get_video_status(task_id: str):
      task = generate_video_task.AsyncResult(task_id)
      if task.ready():
          return {"status": "completed", "video_url": task.result["video_url"]}
      else:
          return {"status": "pending"}
  ```

#### 3. 多平台分发模块（对接官方API/第三方工具）
##### （1）对接方式选择（MVP阶段优先用第三方工具“易媒助手”，减少多平台API适配成本）
- 易媒助手API对接（支持多平台统一发布）：
  ```python
  @celery_app.task
  def publish_to_platforms(
      content_id: int,  # 创作内容ID（关联MySQL的content表）
      platform_ids: list,  # 平台ID（1=公众号，2=小红书，3=抖音）
      publish_time: str  # 发布时间（如“2024-10-01 20:00:00”）
  ):
      # 1. 从MySQL获取内容（文本+图片/视频URL）
      content = get_content_from_mysql(content_id)
      # 2. 调用易媒助手API发布
      url = "https://api.yimeiapi.com/v1/content/publish"
      headers = {"Authorization": "Bearer 你的易媒助手密钥"}
      results = []
      for platform_id in platform_ids:
          platform = {1: "wechat_mp", 2: "xiaohongshu", 3: "douyin"}[platform_id]
          # 适配平台格式
          if platform == "xiaohongshu":
              data = {
                  "platform": platform,
                  "title": content["title"] + " #AI热点",
                  "content": content["text"],
                  "cover_url": content["image_urls"][0],
                  "publish_time": publish_time
              }
          elif platform == "douyin":
              data = {
                  "platform": platform,
                  "title": content["title"],
                  "video_url": content["video_url"],
                  "cover_url": content["image_urls"][0],
                  "publish_time": publish_time
              }
          res = requests.post(url, json=data).json()
          results.append({"platform": platform, "status": res["code"] == 200, "msg": res["msg"]})
      # 3. 更新发布记录到MySQL
      save_publish_record(content_id, results)
      return results
  ```

##### （2）格式自动适配（以图片为例）
用Pillow调整图片尺寸，避免平台格式报错：
```python
from PIL import Image
import requests
from io import BytesIO

def adjust_image_size(image_url, target_size):
    # 下载图片
    res = requests.get(image_url)
    img = Image.open(BytesIO(res.content))
    # 调整尺寸（按比例缩放，避免拉伸）
    img.thumbnail(tuple(map(int, target_size.split("x"))))
    # 保存到内存
    buffer = BytesIO()
    img.save(buffer, format="JPEG")
    buffer.seek(0)
    # 上传到阿里云OSS（MVP阶段可暂存本地，正式环境用OSS）
    oss_url = upload_to_oss(buffer)
    return oss_url
```

#### 4. 管理后台（React + Ant Design Pro）
##### （1）页面结构（核心页面）
1. **登录页**：使用Ant Design Pro的`LoginForm`组件，对接后端登录接口（验证账号密码）；
2. **热点管理页**：
   - 左侧：筛选栏（来源平台、时间范围）；
   - 右侧：表格（展示热点标题、来源、热度、采集时间，操作列“收藏”“创作”）；
   - 关键代码（表格列配置）：
     ```jsx
     const columns = [
       { title: '热点标题', dataIndex: 'title', key: 'title' },
       { title: '来源平台', dataIndex: 'source', key: 'source' },
       { title: '热度值', dataIndex: 'hot_value', key: 'hot_value' },
       { title: '采集时间', dataIndex: 'collect_time', key: 'collect_time', render: (time) => moment(time).format('YYYY-MM-DD HH:mm') },
       { 
         title: '操作', 
         key: 'action', 
         render: (_, record) => (
           <Space>
             <Button onClick={() => handleCollect(record.id)}>收藏</Button>
             <Button onClick={() => navigate(`/create?hotspotId=${record.id}`)}>基于此创作</Button>
           </Space>
         )
       }
     ];
     ```
3. **创作页**：
   - 顶部：选择热点（下拉框，加载AI相关热点）；
   - 中部：文本生成（模型选择、风格选择、生成按钮、富文本编辑器）；
   - 右侧：图片/视频生成（提示词输入、尺寸选择、生成预览）；
4. **分发页**：
   - 顶部：选择发布平台（复选框，如“公众号”“小红书”）；
   - 中部：发布时间设置（立即发布/定时发布）；
   - 底部：提交发布按钮（触发Celery异步任务）。

### （三）部署方案（Docker Compose）
#### 1. `docker-compose.yml`配置（核心服务）
```yaml
version: '3.8'
services:
  # 前端服务
  frontend:
    build: ./frontend
    ports:
      - "80:80"
    depends_on:
      - backend

  # 后端服务（FastAPI）
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - MYSQL_HOST=mysql
      - MYSQL_USER=root
      - MYSQL_PASSWORD=123456
      - REDIS_HOST=redis
      - RABBITMQ_HOST=rabbitmq
      # AI API密钥（加密存储，实际部署用环境变量或配置中心）
      - QWEN_API_KEY=你的通义千问密钥
      - WANX_API_KEY=你的通义万相密钥
      - DOUBAO_API_KEY=你的豆包密钥
    depends_on:
      - mysql
      - redis
      - rabbitmq

  # 异步任务服务（Celery Worker）
  celery_worker:
    build: ./backend
    command: celery -A tasks worker --loglevel=info
    environment:
      - MYSQL_HOST=mysql
      - REDIS_HOST=redis
      - RABBITMQ_HOST=rabbitmq
      - QWEN_API_KEY=你的通义千问密钥
    depends_on:
      - backend
      - rabbitmq

  # 定时任务服务（Celery Beat）
  celery_beat:
    build: ./backend
    command: celery -A tasks beat --loglevel=info
    environment:
      - MYSQL_HOST=mysql
      - REDIS_HOST=redis
      - RABBITMQ_HOST=rabbitmq
    depends_on:
      - celery_worker

  # MySQL数据库
  mysql:
    image: mysql:8.0
    ports:
      - "3306:3306"
    environment:
      - MYSQL_ROOT_PASSWORD=123456
      - MYSQL_DATABASE=content_platform
    volumes:
      - mysql_data:/var/lib/mysql

  # Redis缓存
  redis:
    image: redis:7.0
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

  # RabbitMQ消息队列
  rabbitmq:
    image: rabbitmq:3.12-management
    ports:
      - "5672:5672"
      - "15672:15672"  # 管理界面
    volumes:
      - rabbitmq_data:/var/lib/rabbitmq

volumes:
  mysql_data:
  redis_data:
  rabbitmq_data:
```

#### 2. 部署步骤
1. 准备服务器：Ubuntu 22.04 LTS，安装Docker和Docker Compose；
2. 克隆代码：将前端（React）、后端（Python）代码上传到服务器；
3. 配置环境变量：在`backend/.env`文件中填写API密钥、数据库密码等；
4. 启动服务：`docker-compose up -d`；
5. 初始化数据库：执行`docker-compose exec backend python init_db.py`（创建表结构）；
6. 访问管理后台：浏览器输入服务器IP（如`http://192.168.1.100`），登录即可使用。


### （四）成本估算（月均，国内服务器）
| 项目         | 配置/说明                                                                 | 费用估算（人民币） |
|--------------|--------------------------------------------------------------------------|--------------------|
| 云服务器     | 阿里云ECS（2核4G，50GB SSD，国内节点，如上海）                            | 100-150元/月       |
| 数据库存储   | MySQL（阿里云RDS，2核2G，50GB存储，可选，或用服务器本地MySQL，节省费用）  | 0-80元/月（本地则0）|
| 对象存储（OSS） | 存储图片/视频，初期月均10GB，按阿里云OSS价格（0.12元/GB/月）              | 1.2元/月           |
| AI API调用   | - 通义千问：月均生成100篇长文案（每篇1500字≈5000 tokens），0.01元/1000 tokens → 50元<br>- 通义万相：月均生成200张图，0.5元/张 → 100元<br>- 通义万相视频：月均生成50个视频（30秒/个），10元/个 → 500元<br>（注：可根据实际需求调整，初期可减少视频生成量） | 650元/月（可优化） |
| 第三方工具（易媒助手） | 企业版基础套餐（支持5个平台，月均发布200次）                              | 199元/月           |
| 总计         |                                                                          | 950-1080元/月（若减少视频生成，可降至450-580元/月） |


## 三、MVP上线后验证点
1. **热点采集**：是否1小时更新一次？AI领域筛选是否准确？是否有漏采/误采？
2. **AI生成**：文本/图片/视频是否符合预期？合规检测是否有效？
3. **多平台分发**：是否能成功发布到目标平台？格式是否适配？
4. **管理后台**：操作是否流畅？是否有明显bug（如登录失效、任务卡住）？
5. **成本控制**：AI API调用费用是否在预算内？是否有优化空间（如缓存重复生成的内容）？

根据验证结果，再逐步迭代功能（如增加内容数据分析、多用户权限、更多数据源）。