# -*- coding: utf-8 -*-
"""
config.py —— 全局配置
====================================================
包含：请求头、目标接口、存储路径、爬取参数、超时与限速配置。

说明：
1. B 站网页端接口普遍要求携带 User-Agent 与 Referer，否则返回 -403 或空数据；
2. 本文件集中管理参数，便于统一调整（论文"反爬应对"章节引用此处）。
"""

import os

# ---------------------- 请求头（反爬伪装） ----------------------
# 浏览器 UA：模拟真实 Chrome 浏览器，降低被识别为脚本的概率
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)

# 请求头字典：Referer 表示来源页，B 站接口会校验
HEADERS = {
    "User-Agent": USER_AGENT,
    "Referer": "https://www.bilibili.com/",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9",
}

# ---------------------- 目标接口 / 页面 ----------------------
# 热门视频接口（Ajax 异步加载，开发者工具 Network 抓包获得）
API_POPULAR = "https://api.bilibili.com/x/web-interface/popular"
# 全站排行榜接口
API_RANKING = "https://api.bilibili.com/x/web-interface/ranking/v2"
# 视频详情静态页（用于 requests + XPath/BeautifulSoup 解析演示）
VIDEO_PAGE = "https://www.bilibili.com/video/{bvid}"

# ---------------------- 爬取参数 ----------------------
PAGE_SIZE = 50        # 每页数量
POPULAR_PAGES = 2     # 热门视频翻页数（2 页 x 50 = 100 条）
RANKING_RID = 0       # 排行榜分区：0 = 全站
RANKING_TYPE = "all"  # 排行榜类型：all = 全部

# 反爬限速：每次请求间隔（秒），遵守服务器频率限制
REQUEST_DELAY = 1.0
# 单次请求超时（秒）
TIMEOUT = 10
# 最大重试次数（应对偶发网络抖动 / 429）
MAX_RETRY = 3

# ---------------------- 存储路径 ----------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
IMAGE_DIR = os.path.join(BASE_DIR, "images")

# 输出文件
CSV_POPULAR = os.path.join(DATA_DIR, "bili_popular.csv")
CSV_RANKING = os.path.join(DATA_DIR, "bili_ranking.csv")
JSON_ALL = os.path.join(DATA_DIR, "bili_videos.json")

# 确保目录存在
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(IMAGE_DIR, exist_ok=True)
