# -*- coding: utf-8 -*-
"""
make_diagrams.py —— 生成论文所需的两张图：
    图1 系统总体流程图
    图2 爬虫架构图
用 matplotlib 的方框 + 箭头绘制，输出到 images/ 目录。
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

import config

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "SimSun"]
plt.rcParams["axes.unicode_minus"] = False


def box(ax, xy, w, h, text, fc="#D6E4F0", ec="#2E5E8C"):
    """画一个圆角矩形文本框。"""
    ax.add_patch(FancyBboxPatch(xy, w, h,
                                boxstyle="round,pad=0.02,rounding_size=0.06",
                                fc=fc, ec=ec, lw=1.4))
    ax.text(xy[0] + w / 2, xy[1] + h / 2, text,
            ha="center", va="center", fontsize=10)


def arrow(ax, p1, p2):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>",
                                 mutation_scale=14, lw=1.2, color="#333333"))


def fig_flowchart(path):
    """图1 系统总体流程图"""
    fig, ax = plt.subplots(figsize=(7, 9.2))
    ax.set_xlim(0, 10); ax.set_ylim(0, 13)
    ax.axis("off")

    steps = [
        ("开始", "#FCE8D5"),
        ("构造请求（UA/Referer）\n请求限速·异常重试", "#D6E4F0"),
        ("发送 HTTP 请求\nrequests / Scrapy 下载器", "#D6E4F0"),
        ("获取响应\n（HTML 页面 / JSON 数据）", "#D6E4F0"),
        ("解析数据\nXPath / BS4 / 正则 / JSON", "#D9EAD3"),
        ("AI 辅助解析\n标题清洗·标签抽取（可选）", "#D9EAD3"),
        ("数据去重与校验\n按 bvid 去重", "#F3E5C9"),
        ("数据存储\nCSV / JSON / MongoDB", "#F3E5C9"),
        ("统计与可视化\n数据量·完整率·去重率", "#E4D7F0"),
        ("结束", "#FCE8D5"),
    ]

    x = 3.2; w = 3.6; h = 0.95; gap = 1.22
    y = 12.0
    centers = []
    for i, (text, fc) in enumerate(steps):
        yi = y - i * gap
        box(ax, (x, yi), w, h, text, fc=fc)
        centers.append((x + w / 2, yi + h / 2))

    for i in range(len(centers) - 1):
        arrow(ax, (centers[i][0], centers[i][1] - h / 2),
              (centers[i + 1][0], centers[i + 1][1] + h / 2))

    ax.set_title("图1  系统总体流程图", fontsize=12)
    plt.tight_layout()
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print("已生成", path)


def fig_architecture(path):
    """图2 爬虫架构图（三层：采集层 / 解析层 / 存储展示层）"""
    fig, ax = plt.subplots(figsize=(9.5, 6.5))
    ax.set_xlim(0, 12); ax.set_ylim(0, 9)
    ax.axis("off")

    # 顶部数据源
    box(ax, (1.2, 7.3), 9.6, 1.0,
        "数据源：B 站视频详情页（HTML）/ 热门·排行榜接口（JSON）", fc="#FCE8D5")

    # 采集层
    box(ax, (0.4, 4.9), 3.6, 1.7,
        "采集层\nrequests 请求\nUA/Referer 伪装\n限速·重试", fc="#D6E4F0")
    box(ax, (4.2, 4.9), 3.6, 1.7,
        "调度层\nScrapy 引擎\nSpiders 组件\n并发控制", fc="#D6E4F0")
    box(ax, (8.0, 4.9), 3.6, 1.7,
        "解析层\nXPath / BS4 / 正则\nJSON 解析\nAI 辅助(可选)", fc="#D9EAD3")

    # 中间层箭头（数据源 -> 三层）
    for cx in (2.2, 6.0, 9.8):
        arrow(ax, (cx, 7.3), (cx, 6.7))

    # 数据管道
    box(ax, (0.4, 2.3), 5.6, 1.6,
        "Item Pipeline（Scrapy）\n去重管道 → 清洗管道 → 存储管道", fc="#F3E5C9")
    box(ax, (6.4, 2.3), 5.2, 1.6,
        "存储层\nCSV / JSON 文件\nMongoDB（PyMongo）", fc="#F3E5C9")

    for cx in (2.2, 6.0, 9.8):
        arrow(ax, (cx, 4.9), (cx if cx != 9.8 else 9.0, 3.9))
    arrow(ax, (4.2, 4.9), (4.2, 3.9))
    arrow(ax, (3.2, 2.3), (3.2, 1.6))
    arrow(ax, (9.0, 2.3), (9.0, 1.6))

    box(ax, (0.4, 0.2), 11.2, 1.2,
        "分析与展示：统计（数据量/字段完整率/去重率）· 可视化图表 · 样例展示", fc="#E4D7F0")

    ax.set_title("图2  爬虫系统架构图", fontsize=12)
    plt.tight_layout()
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print("已生成", path)


if __name__ == "__main__":
    fig_flowchart(os.path.join(config.IMAGE_DIR, "fig_flowchart.png"))
    fig_architecture(os.path.join(config.IMAGE_DIR, "fig_architecture.png"))
