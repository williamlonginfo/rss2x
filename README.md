# RSS to Twitter

定时抓取指定 RSS Feed 并自动发布到 Twitter，支持图片上传。

## 功能特性

- 定时抓取 RSS 源内容
- 自动发布到 Twitter
- 支持 RSS 中包含的图片自动下载并上传发布
- 防止重复发布（基于条目 ID 记录）
- Google App Engine 原生支持

## 项目结构

```
rss2x/
├── app.yaml.template            # Google App Engine 配置模板
├── main.py                     # Flask 应用入口
├── rss_fetcher.py              # RSS 抓取模块
├── twitter_poster.py           # Twitter API 集成
├── scheduler.py                # 任务调度器
├── requirements.txt            # Python 依赖
├── config_local.py             # 本地配置文件（不上传）
├── config_local_template.py   # 配置模板
├── .env.template               # 环境变量模板
└── .gitignore                  # Git 忽略配置
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 Twitter API

复制配置文件模板并填写你的密钥：

```bash
cp config_local_template.py config_local.py
```

编辑 `config_local.py`：

```python
TWITTER_API_KEY = '你的API_KEY'
TWITTER_API_SECRET = '你的API_SECRET'
TWITTER_ACCESS_TOKEN = '你的ACCESS_TOKEN'
TWITTER_ACCESS_TOKEN_SECRET = '你的ACCESS_TOKEN_SECRET'
RSS_URL = 'https://example.com/rss/feed'
POLLING_INTERVAL_MINUTES = 30
```

### 3. 运行测试

```bash
python main.py
```

访问 `http://localhost:8080/check` 手动触发一次检查和发布。

## 部署到 Google App Engine

### 1. 配置 app.yaml

复制配置模板并填写实际值：

```bash
cp app.yaml.template app.yaml
```

编辑 `app.yaml` 中的环境变量，替换为你的实际值：

```yaml
env_variables:
  TWITTER_API_KEY: '你的API_KEY'
  TWITTER_API_SECRET: '你的API_SECRET'
  TWITTER_ACCESS_TOKEN: '你的ACCESS_TOKEN'
  TWITTER_ACCESS_TOKEN_SECRET: '你的ACCESS_TOKEN_SECRET'
  RSS_URL: 'https://example.com/rss/feed'
  POLLING_INTERVAL_MINUTES: '30'
```

> ⚠️ `app.yaml` 包含敏感信息，已加入 `.gitignore`，不会上传到版本控制

### 2. 部署

```bash
gcloud app deploy
```

## API 端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/` | GET | 服务状态 |
| `/check` | GET | 手动触发一次 RSS 检查和发布 |
| `/health` | GET | 健康检查 |

## Twitter API 申请

如果还没有 Twitter Developer 账号：

1. 访问 [Twitter Developer Portal](https://developer.twitter.com/)
2. 创建项目和应用
3. 获取以下密钥：
   - API Key
   - API Secret
   - Access Token
   - Access Token Secret
4. 确保应用权限为 "Read and Write"

## 注意事项

- `config_local.py` 和 `app.yaml` 包含敏感信息，已加入 `.gitignore`，不会上传到版本控制
- `app.yaml` 需要部署前手动配置（参考上方部署步骤）
- 默认每 30 分钟检查一次 RSS，可在 `POLLING_INTERVAL_MINUTES` 修改
- Twitter 推文长度限制 280 字符，超过会自动截断

## 依赖说明

- `feedparser`: RSS 解析
- `tweepy`: Twitter API 客户端
- `requests`: HTTP 请求
- `Flask`: Web 框架
- `APScheduler`: 定时任务调度
- `gunicorn`: WSGI 服务器（GAE 使用）
