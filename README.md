# 基于 AI 辅助的 B 站主题网络数据采集系统

> **⚠️ 免责声明**
> 本项目**仅作学习用途**，是《AI爬虫与反爬虫》课程论文的配套源码，仅供课程教学
> 与技术交流演示，严禁用于任何商业用途，也不得对 B 站服务器进行高频、大规模或
> 恶意的数据采集。使用时应遵守 B 站 `robots.txt` 协议、用户协议及相关法律法规，
> 尊重网站数据权利，勿采集他人隐私、付费或版权内容。因不当使用本代码所产生的一切
> 后果，由使用者自行承担。

本项目是《AI爬虫与反爬虫》课程论文的配套源码，实现一个面向 **B 站视频数据** 的
主题网络数据采集系统，覆盖：静态网页解析、Ajax/API 接口采集、Scrapy 工程化、
数据存储（CSV/JSON/MongoDB）与数据统计可视化。

## 1. 环境要求

- Python 3.9 ~ 3.14
- 依赖库（见 `requirements.txt`）

```bash
pip install -r requirements.txt
```

> 本项目开发环境：Windows 11 + Python 3.14.2。

## 2. 项目结构

```
bilibili_spider/
├── config.py             # 全局配置（请求头/接口/路径/限速/重试）
├── spider_requests.py    # 静态网页爬虫：requests + XPath/BeautifulSoup/正则
├── spider_api.py         # Ajax/API 接口爬虫：热门+排行榜（含反爬应对）
├── ai_assist.py          # AI 辅助文本解析（规则解析 + 大模型可插拔接口）
├── storage.py            # 存储层：CSV/JSON + MongoDB(PyMongo) 方案
├── analyze.py            # 数据统计（数据量/完整率/去重率）+ 可视化
├── run_all.py            # 一键运行入口
├── requirements.txt
├── data/                 # 采集结果（CSV/JSON）与统计摘要
├── images/               # 可视化图表（PNG）
└── scrapy_bili/          # Scrapy 工程
    ├── scrapy.cfg
    └── bilibili/
        ├── items.py          # Item 定义
        ├── pipelines.py      # 去重/落盘/MongoDB 管道
        ├── middlewares.py    # 请求头伪装中间件
        ├── settings.py       # 工程配置
        └── spiders/popular.py# 爬虫
```

## 3. 快速运行

### 3.1 一键运行（自定义爬虫 + 分析）

```bash
python run_all.py
```

等价于依次执行：

```bash
python spider_requests.py   # 静态页面解析（XPath/BS4/正则）
python spider_api.py        # 接口采集（热门 2 页 + 排行榜，含反爬）
python analyze.py           # 统计 + 生成图表
```

采集结果写入 `data/`，图表写入 `images/`。

### 3.2 运行 Scrapy 工程

```bash
cd scrapy_bili
scrapy crawl bilibili -O output/bili_scrapy.json
```

或：

```bash
cd scrapy_bili
scrapy crawl bilibili
```

> 说明：Scrapy 工程代码完整、可运行于标准环境（Python 3.9~3.13 或 Linux/macOS）。
> 本项目开发环境为 Windows + Python 3.14 + Scrapy 2.20，该组合下 Scrapy 的
> 异步引擎存在已知兼容性问题（`start_requests` 不被调度、爬取 0 页），属环境
> 问题而非代码问题。如遇此情况，请改用 Python 3.9~3.13 环境运行 Scrapy，
> 或直接使用 3.1 节的自定义爬虫（功能等价，已产出全部数据与图表）。

## 4. 反爬与合规说明

- B 站网页端接口要求携带 `User-Agent` 与 `Referer`，否则返回风控错误；
- 本系统采用：请求头伪装、请求限速（1 秒/次）、异常重试、去重；
- `api.bilibili.com/robots.txt` 为 `Disallow: /`，故 Scrapy 工程关闭了
  `ROBOTSTXT_OBEY`（代码中已注释说明）；
- 本系统仅用于课程教学，以极低频率、非商业目的采集少量公开数据，
  实际生产环境应遵守 robots 协议并尽量使用官方开放接口。

## 5. 数据说明

| 文件 | 内容 |
|------|------|
| `data/bili_popular.csv` | 热门视频 100 条 |
| `data/bili_ranking.csv` | 排行榜视频 100 条 |
| `data/bili_videos.json` | 合并去重后 172 条 |
| `data/summary.json` | 统计摘要（数据量/完整率/去重率） |
| `images/fig_*.png` | 4 张可视化图表 |
