#!/usr/bin/env python3
"""LLM 客户端

用于调用 OpenAI 兼容格式的 API (如 DeepSeek, Qwen 等)。
"""

import os
import sys
from typing import List, Dict, Optional
from dotenv import load_dotenv

# 自动加载当前目录或父目录的 .env 文件
load_dotenv()

try:
    import openai
except ImportError:
    print("错误：未找到 openai 库。请运行 'pip install openai' 安装。", file=sys.stderr)
    sys.exit(1)

class LLMClient:
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None, model: Optional[str] = None):
        """
        初始化 LLM 客户端。
        优先从环境变量读取配置。
        """
        self.api_key = api_key or os.getenv("LLM_API_KEY")
        self.base_url = base_url or os.getenv("LLM_BASE_URL", "https://api.deepseek.com")
        self.model = model or os.getenv("LLM_MODEL", "deepseek-chat")

        if not self.api_key:
            print("警告：未设置 LLM_API_KEY 环境变量。", file=sys.stderr)

        self.client = openai.OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )

    def chat(self, prompt: str, system_prompt: str = "你是一个专业的情感分析师和人格建模专家。", temperature: float = 0.7) -> str:
        """发送对话请求"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt},
                ],
                temperature=temperature,
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"LLM 调用失败: {e}", file=sys.stderr)
            return f"Error: {str(e)}"

if __name__ == "__main__":
    # 简单的测试逻辑
    client = LLMClient()
    if client.api_key:
        print(f"正在使用模型: {client.model} @ {client.base_url}")
        # print(client.chat("你好，请简要介绍一下你自己。"))
    else:
        print("请先设置 LLM_API_KEY 环境变量再运行测试。")
