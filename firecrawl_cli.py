#!/usr/bin/env python3
"""
Firecrawl CLI for OpenClaw
提供网页抓取、搜索、结构化提取等功能
"""

import os
import sys
import json
import argparse
from typing import Optional, List, Dict, Any

# 检查并安装依赖
try:
    from firecrawl import Firecrawl
    from pydantic import create_model, BaseModel, Field
    from typing import Optional, List
except ImportError:
    print("正在安装 firecrawl-py...")
    os.system(f"{sys.executable} -m pip install firecrawl-py -q")
    from firecrawl import Firecrawl
    from pydantic import create_model, BaseModel, Field


class FirecrawlTool:
    """Firecrawl 工具类"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("FIRECRAWL_API_KEY")
        if not self.api_key:
            raise ValueError("请设置 FIRECRAWL_API_KEY 环境变量或传入 api_key 参数")
        self.app = Firecrawl(api_key=self.api_key)
    
    def scrape(self, url: str, formats: List[str] = None) -> Dict[str, Any]:
        """抓取网页内容"""
        if formats is None:
            formats = ["markdown"]
        
        try:
            doc = self.app.scrape(url, formats=formats)
            return {
                "success": True,
                "url": url,
                "markdown": doc.markdown[:5000] if doc.markdown else "",  # 限制长度
                "html": doc.html[:5000] if doc.html else "",
                "metadata": {
                    "title": doc.metadata.title if doc.metadata else None,
                    "description": doc.metadata.description if doc.metadata else None,
                    "source_url": doc.metadata.source_url if doc.metadata else None,
                }
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def search(self, query: str, limit: int = 5) -> Dict[str, Any]:
        """搜索网页"""
        try:
            results = self.app.search(query, limit=limit)
            return {
                "success": True,
                "query": query,
                "results": [
                    {
                        "title": r.title,
                        "url": r.url,
                        "markdown": r.markdown[:1000] if r.markdown else ""
                    }
                    for r in results.data
                ]
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def map(self, url: str) -> Dict[str, Any]:
        """发现网站链接"""
        try:
            result = self.app.map(url)
            return {
                "success": True,
                "url": url,
                "links": [
                    {"url": link.url, "title": link.title, "description": link.description}
                    for link in result.links
                ][:50]  # 限制数量
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def extract(self, urls: List[str], schema: Dict[str, Any]) -> Dict[str, Any]:
        """从网页提取结构化数据"""
        try:
            # 创建动态 Pydantic 模型
            field_definitions = {}
            for name, field_info in schema.items():
                if isinstance(field_info, dict):
                    field_type = field_info.get("type", "str")
                    description = field_info.get("description", "")
                    if field_type == "str":
                        field_definitions[name] = (str, Field(description=description))
                    elif field_type == "int":
                        field_definitions[name] = (int, Field(description=description))
                    elif field_type == "list":
                        field_definitions[name] = (list, Field(description=description))
            
            if not field_definitions:
                # 简单模式：直接返回原始数据
                result = self.app.extract(urls=urls, prompt=json.dumps(schema))
                return {"success": True, "data": str(result.data)}
            
            SchemaModel = create_model("Schema", **field_definitions)
            result = self.app.extract(urls=urls, schema=SchemaModel)
            return {"success": True, "data": result.data}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def agent(self, prompt: str, model: str = "spark-1-mini") -> Dict[str, Any]:
        """使用 AI Agent 自动收集数据"""
        try:
            result = self.app.agent(prompt=prompt, model=model)
            return {
                "success": True,
                "prompt": prompt,
                "result": result.data,
                "sources": result.sources if hasattr(result, 'sources') else []
            }
        except Exception as e:
            return {"success": False, "error": str(e)}


def main():
    parser = argparse.ArgumentParser(description="Firecrawl CLI for OpenClaw")
    parser.add_argument("command", choices=["scrape", "search", "map", "extract", "agent"],
                        help="命令")
    parser.add_argument("--url", help="URL (用于 scrape/map/extract)")
    parser.add_argument("--query", help="搜索查询 (用于 search/agent)")
    parser.add_argument("--api-key", help="Firecrawl API Key")
    parser.add_argument("--limit", type=int, default=5, help="结果数量限制")
    parser.add_argument("--formats", nargs="+", default=["markdown"], help="输出格式")
    parser.add_argument("--schema", type=json.loads, default={}, help="提取 schema (JSON)")
    parser.add_argument("--model", default="spark-1-mini", help="Agent 模型")
    
    args = parser.parse_args()
    
    try:
        tool = FirecrawlTool(api_key=args.api_key)
        
        if args.command == "scrape":
            if not args.url:
                print(json.dumps({"error": "需要 --url 参数"}))
                sys.exit(1)
            result = tool.scrape(args.url, args.formats)
        
        elif args.command == "search":
            if not args.query:
                print(json.dumps({"error": "需要 --query 参数"}))
                sys.exit(1)
            result = tool.search(args.query, args.limit)
        
        elif args.command == "map":
            if not args.url:
                print(json.dumps({"error": "需要 --url 参数"}))
                sys.exit(1)
            result = tool.map(args.url)
        
        elif args.command == "extract":
            if not args.url:
                print(json.dumps({"error": "需要 --url 参数"}))
                sys.exit(1)
            urls = args.url.split(",")
            result = tool.extract(urls, args.schema)
        
        elif args.command == "agent":
            if not args.query:
                print(json.dumps({"error": "需要 --query 参数"}))
                sys.exit(1)
            result = tool.agent(args.query, args.model)
        
        print(json.dumps(result, ensure_ascii=False, indent=2))
        
    except Exception as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False))
        sys.exit(1)


if __name__ == "__main__":
    main()
