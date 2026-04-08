# 🔥 Firecrawl - 智能网页抓取与数据提取

## 概述

Firecrawl 是一个强大的网页抓取工具，可以把任意网页转换为 Markdown、JSON 等结构化数据。支持搜索、抓取、交互、爬取整个网站、AI 提取结构化数据等功能。

**本 Skill 已完成安装配置，可直接使用！**

## 快速开始

### 设置 API Key

1. 访问 https://firecrawl.dev 注册账号
2. 在 Dashboard 获取 API Key
3. 设置环境变量：
   ```bash
   set FIRECRAWL_API_KEY=fc-你的API密钥
   ```

### 基本用法

```python
from firecrawl import Firecrawl

app = Firecrawl(api_key="fc-xxx")

# 抓取网页
doc = app.scrape("https://example.com", formats=["markdown"])
print(doc.markdown)

# 搜索
results = app.search("python web scraping", limit=5)

# 爬取整个网站
docs = app.crawl("https://docs.example.com", limit=50)

# AI 提取结构化数据
result = app.agent(prompt="查找这个网站的所有价格方案")
```

## 核心功能

| 功能 | 命令 | 说明 |
|------|------|------|
| **Scrape** | `firecrawl scrape --url URL` | 抓取单个网页 |
| **Search** | `firecrawl search --query "关键词"` | 搜索并获取内容 |
| **Map** | `firecrawl map --url URL` | 发现网站链接结构 |
| **Crawl** | `app.crawl(url, limit=N)` | 爬取整个网站 |
| **Extract** | `app.extract(urls, schema=...)` | AI 提取结构化数据 |
| **Agent** | `app.agent(prompt="...")` | 描述需求，AI 自动收集 |

## 实用场景

### 场景 1：抓取网页内容
```
firecrawl scrape --url https://news.ycombinator.com
```

### 场景 2：搜索并研究话题
```python
results = app.search("best AI tools 2024", limit=10)
for r in results.data:
    print(f"{r.title}\n{r.markdown[:200]}...\n")
```

### 场景 3：爬取文档网站
```python
docs = app.crawl("https://docs.python.org", limit=100)
for doc in docs.data:
    # 处理每个页面
    print(doc.markdown)
```

### 场景 4：提取竞品价格信息
```python
class PricePlan(BaseModel):
    name: str
    price: str
    features: list[str]

result = app.extract(
    urls=["https://notion.so/pricing"],
    schema=PricePlan
)
```

### 场景 5：AI 智能研究助理
```python
result = app.agent(
    prompt="帮我调研竞品的功能差异，输出对比表格",
    model="spark-1-pro"  # 可选：spark-1-mini (便宜60%) 或 spark-1-pro (更精准)
)
```

## CLI 命令行工具

```bash
# 抓取网页
python firecrawl_cli.py scrape --url https://example.com

# 搜索
python firecrawl_cli.py search --query "AI trends" --limit 10

# 发现链接
python firecrawl_cli.py map --url https://example.com

# AI 提取（需要 schema）
python firecrawl_cli.py extract --url https://example.com --schema '{"name": {"type": "str"}}'

# AI Agent
python firecrawl_cli.py agent --query "查找 GitHub 热门项目"
```

## 限制说明

- **免费额度**：每月有限抓取次数（查看 https://firecrawl.dev/pricing）
- **需要 API Key**：否则无法使用
- **遵守规则**：请尊重网站的 robots.txt 和服务条款

## 官方资源

- 🌐 官网：https://firecrawl.dev
- 📖 文档：https://docs.firecrawl.dev
- 🐙 GitHub：https://github.com/mendableai/firecrawl
- 💬 Discord：https://discord.gg/firecrawl
