# -*- coding: utf-8 -*-
"""
spider_requests.py —— 静态网页爬虫（requests + XPath / BeautifulSoup / 正则）
====================================================================
演示内容（对应论文 二.1 章节）：
1. 使用 requests 发送 HTTP 请求，设置 User-Agent / Referer / Cookie；
2. 处理常见网络异常：超时、非 200 状态码、重试；
3. 用三种解析方式提取目标字段：
     * lxml + XPath  —— 解析 <meta> 标签（og:title / og:description / keywords）
     * BeautifulSoup —— 解析 <title> 与 <meta>
     * 正则表达式    —— 提取页面内嵌的 window.__INITIAL_STATE__ JSON

运行：python spider_requests.py

注意：本项目仅作学习用途，请遵守 B 站 robots 协议与用户协议，控制请求频率，
     严禁商业用途及大规模采集。
"""

import json
import re
import time

import requests
from bs4 import BeautifulSoup
from lxml import etree

import config


# ------------------------------------------------------------
# 1. 带重试与异常处理的请求封装
# ------------------------------------------------------------
def fetch(url, headers=None, timeout=config.TIMEOUT, retry=config.MAX_RETRY):
    """发送 GET 请求，处理超时 / 非 200 / 网络异常，失败自动重试。"""
    headers = headers or config.HEADERS
    for i in range(1, retry + 1):
        try:
            resp = requests.get(url, headers=headers, timeout=timeout)
            # 非 200 状态码视为失败（B 站常见 412 / 429 / 403）
            if resp.status_code != 200:
                print(f"  [!] HTTP {resp.status_code}，第 {i} 次尝试 -> {url}")
                time.sleep(config.REQUEST_DELAY * i)
                continue
            return resp
        except requests.exceptions.Timeout:
            print(f"  [!] 请求超时，第 {i} 次重试 -> {url}")
        except requests.exceptions.RequestException as e:
            print(f"  [!] 请求异常 {e}，第 {i} 次重试 -> {url}")
        time.sleep(config.REQUEST_DELAY * i)
    print(f"  [x] 多次重试仍失败，放弃 -> {url}")
    return None


# ------------------------------------------------------------
# 2. 静态页面解析：视频详情页（三种解析方式对比）
# ------------------------------------------------------------
def parse_video_page(bvid):
    """解析单个视频详情页，返回标准化字段字典。"""
    url = config.VIDEO_PAGE.format(bvid=bvid)
    resp = fetch(url)
    if resp is None:
        return None

    html = resp.text
    result = {"bvid": bvid, "source": "page"}

    # ---- 方式一：lxml + XPath 提取 og 元数据 ----
    tree = etree.HTML(html)
    def xpath_one(xp):
        nodes = tree.xpath(xp)
        return nodes[0].strip() if nodes else None

    title = xpath_one('//meta[@property="og:title"]/@content')
    desc = xpath_one('//meta[@property="og:description"]/@content')
    keywords = xpath_one('//meta[@name="keywords"]/@content')
    image = xpath_one('//meta[@property="og:image"]/@content')

    # 标题形如 "视频标题_UP主_bilibili"，拆出标题与 UP 主
    if title:
        parts = [p for p in title.split("_") if p]
        result["title"] = parts[0] if parts else title
        if len(parts) >= 3:
            result["owner"] = parts[1]                 # 标题_UP主_bilibili
        elif len(parts) == 2 and parts[1] != "bilibili":
            result["owner"] = parts[1]

    # ---- 方式二：BeautifulSoup 解析 <title> 与 <meta> ----
    soup = BeautifulSoup(html, "lxml")
    soup_title = soup.title.string.strip() if soup.title else None

    # ---- 方式三：正则提取页面内嵌 JSON（__INITIAL_STATE__） ----
    m = re.search(r"window\.__INITIAL_STATE__\s*=\s*(\{.*?\})\s*;</script>",
                  html, re.S)
    if m:
        try:
            init = json.loads(m.group(1))
            video_data = (init.get("videoData") or {})
            result["desc"] = video_data.get("desc") or desc
            result["pubdate"] = video_data.get("pubdate")
        except json.JSONDecodeError:
            result["desc"] = desc

    result.setdefault("desc", desc)
    result["keywords"] = keywords
    result["pic"] = image
    return result


# ------------------------------------------------------------
# 主入口
# ------------------------------------------------------------
def main():
    print("=" * 60)
    print("静态网页爬虫：requests + XPath / BeautifulSoup / 正则")
    print("=" * 60)

    # 用热门接口先拿到几个真实 bvid，再逐一解析详情页
    demo_bvids = ["BV1QWkXzdEAe", "BV1sF1rzWERJ"]

    rows = []
    for bvid in demo_bvids:
        print(f"\n>>> 解析视频详情页 {bvid}")
        r = parse_video_page(bvid)
        if r:
            print(f"    标题: {r.get('title')}")
            print(f"    UP主: {r.get('owner')}")
            print(f"    简介: {(r.get('desc') or '')[:40]}")
            print(f"    封面: {r.get('pic')}")
            print(f"    关键词: {r.get('keywords')}")
            rows.append(r)
        time.sleep(config.REQUEST_DELAY)

    if rows:
        from storage import save_json
        import os
        save_json(rows, os.path.join(config.DATA_DIR, "bili_page_parse.json"))
    print("\n[完成] 静态页面解析结束")


if __name__ == "__main__":
    main()
