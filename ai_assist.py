# -*- coding: utf-8 -*-
"""
ai_assist.py —— AI 辅助文本解析模块
====================================================================
对应论文 二.1(2) "AI 辅助（如 Crawl4AI / 大模型）在文本解析中的应用"。

设计思路（"规则解析为主，AI 辅助为增强"的可插拔架构）：

1. 默认实现（RuleExtractor）：用正则/规则完成字段抽取，零依赖、可离线运行；
2. 增强实现（LLMExtractor）：定义统一接口 extract(text) -> dict，
   内部可替换为任意大模型 / Crawl4AI 调用，用于处理"标题脏数据清洗、
   简介信息抽取、关键词/情感标签生成"等规则难以覆盖的任务。

这样做的意义：爬虫主体不依赖大模型即可稳定运行，AI 作为可选的
"增强层"介入文本解析，符合工程上"规则兜底、模型提效"的实践。
"""

import re


class RuleExtractor:
    """规则解析器：清洗文本、提取标签，作为基线实现。"""

    @staticmethod
    def clean_title(title: str) -> str:
        """清洗标题：去除空白、控制字符、常见广告前缀。"""
        if not title:
            return ""
        title = re.sub(r"\s+", " ", title).strip()
        title = re.sub(r"^(【.*?】|\[.*?\]|\s*)+", "", title)
        return title

    @staticmethod
    def extract_tags(text: str, limit=5):
        """从简介文本中抽取 #话题# 标签（B 站简介常用格式）。"""
        if not text:
            return []
        tags = re.findall(r"#([^#\s]+)#", text)
        return tags[:limit]

    def extract(self, item: dict) -> dict:
        """对单条视频数据做规则清洗，返回增强字段。"""
        title = self.clean_title(item.get("title") or "")
        tags = self.extract_tags(item.get("desc") or "")
        return {"title_clean": title, "tags": tags}


class LLMExtractor:
    """大模型 / Crawl4AI 辅助解析器（统一接口，可按需接入）。

    接入方式示例（需自行填写 API Key）：

        from openai import OpenAI
        client = OpenAI(api_key="sk-xxx", base_url="https://api.deepseek.com")
        resp = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": prompt}],
        )
        return json.loads(resp.choices[0].message.content)
    """

    SYSTEM_PROMPT = (
        "你是数据清洗助手。从给定视频信息中抽取字段，只输出 JSON，"
        "不要输出多余文字。字段：category(内容分类)、sentiment(情感倾向"
        "：正面/中性/负面)、summary(一句话摘要)、keywords(关键词列表)。"
    )

    def __init__(self, api_key=None, base_url=None, model=None):
        self.api_key = api_key
        self.base_url = base_url
        self.model = model

    def build_prompt(self, item: dict) -> str:
        return (f"视频标题：{item.get('title')}\n"
                f"简介：{item.get('desc') or ''}\n"
                f"分区：{item.get('tname')}\n"
                "请按要求抽取字段。")

    def extract(self, item: dict):
        """调用大模型抽取结构化字段。未配置 API Key 时返回 None。"""
        if not self.api_key:
            return None
        # 此处为占位实现，实际接入大模型 / Crawl4AI 时替换下方逻辑
        # import json
        # ... 调用 API，返回 dict ...
        raise NotImplementedError(
            "请在 LLMExtractor.extract 中接入你的大模型 / Crawl4AI 调用")


def extract(item: dict, use_llm=False):
    """统一入口：默认规则解析；use_llm=True 时尝试大模型。"""
    result = RuleExtractor().extract(item)
    if use_llm:
        llm = LLMExtractor()
        extra = llm.extract(item)
        if extra:
            result.update(extra)
    return result


if __name__ == "__main__":
    demo = {
        "title": "  【整活】B 站百大 UP 主名场面盘点 #搞笑# #盘点# ",
        "desc": "整理了今年最热门的 100 个名场面 #年度盘点# #鬼畜#",
        "tname": "搞笑",
    }
    r = extract(demo)
    print("清洗前标题:", demo["title"])
    print("清洗后标题:", r["title_clean"])
    print("抽取标签  :", r["tags"])
