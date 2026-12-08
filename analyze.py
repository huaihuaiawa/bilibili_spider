# -*- coding: utf-8 -*-
"""
analyze.py —— 数据统计与可视化
====================================================================
对应论文 三.1(2)：输出采集数据量、字段完整率、去重率等统计，
并对采集结果做样例展示与基本可视化。

运行：python analyze.py
"""

import json
import os

import matplotlib
matplotlib.use("Agg")  # 无界面环境也能保存图片
import matplotlib.pyplot as plt
import pandas as pd

import config
import storage

# 中文字体配置（Windows 下用微软雅黑/黑体）
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "SimSun"]
plt.rcParams["axes.unicode_minus"] = False


def load_data():
    """读取热门+排行榜两份 CSV，合并去重后返回 DataFrame。"""
    frames = []
    for path in (config.CSV_POPULAR, config.CSV_RANKING):
        if os.path.exists(path):
            frames.append(pd.read_csv(path))
        else:
            print(f"未找到 {path}，请先运行 python spider_api.py")
    if not frames:
        return None
    raw = pd.concat(frames, ignore_index=True)
    raw_total = len(raw)
    deduped = raw.drop_duplicates(subset=["bvid"])
    deduped.attrs["raw_total"] = raw_total
    return deduped


def completeness(df, fields):
    """计算字段完整率（非空占比）。"""
    total = len(df)
    res = {}
    for col in fields:
        if col in df.columns:
            res[col] = round(df[col].notna().sum() / total * 100, 2)
        else:
            res[col] = 0.0
    return res


def main():
    df = load_data()
    if df is None or len(df) == 0:
        return

    # ---------------- 基础统计 ----------------
    print("=" * 60)
    print("数据采集结果统计")
    print("=" * 60)
    raw_total = df.attrs.get("raw_total", len(df))
    unique_bvid = df["bvid"].nunique()
    dedupe_rate = round((1 - unique_bvid / raw_total) * 100, 2) if raw_total else 0
    print(f"采集原始记录总数    : {raw_total}")
    print(f"去重后唯一视频数    : {unique_bvid}")
    print(f"去重率              : {dedupe_rate}%")
    print(f"数据来源分布        : {dict(df['source'].value_counts())}")
    print(f"一级分区数量        : {df['tname'].nunique()}")

    fields = ["title", "owner", "tname", "view", "danmaku", "reply",
              "favorite", "coin", "like", "share", "pic", "duration"]
    comp = completeness(df, fields)
    print("\n字段完整率：")
    for k, v in comp.items():
        print(f"  {k:10s}: {v}%")

    print("\n数值型字段描述统计：")
    num_cols = ["view", "danmaku", "reply", "favorite", "coin", "like",
                "share", "duration"]
    print(df[num_cols].describe().round(1).to_string())

    print("\n样例数据（前 5 条）：")
    show = ["bvid", "title", "owner", "tname", "view", "danmaku", "like"]
    print(df[show].head().to_string())

    # ---------------- 可视化 ----------------
    # 图 1：一级分区视频数量分布
    fig1 = df["tname"].value_counts().head(12)
    plt.figure(figsize=(10, 5))
    fig1.plot(kind="bar", color="#4C78A8")
    plt.title("B 站热门视频一级分区数量分布")
    plt.xlabel("分区"); plt.ylabel("视频数量")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(os.path.join(config.IMAGE_DIR, "fig_partition.png"), dpi=150)
    plt.close()

    # 图 2：播放量 TOP10
    top10 = df.nlargest(10, "view")[["title", "view"]].iloc[::-1]
    plt.figure(figsize=(10, 5.5))
    plt.barh(top10["title"].astype(str).str[:16], top10["view"], color="#F58518")
    plt.title("播放量 TOP10 视频")
    plt.xlabel("播放量")
    plt.tight_layout()
    plt.savefig(os.path.join(config.IMAGE_DIR, "fig_top10.png"), dpi=150)
    plt.close()

    # 图 3：播放量与点赞数关系散点图
    plt.figure(figsize=(8, 6))
    plt.scatter(df["view"], df["like"], s=15, alpha=0.6, color="#72B7B2")
    plt.title("播放量 vs 点赞数 散点图")
    plt.xlabel("播放量"); plt.ylabel("点赞数")
    plt.tight_layout()
    plt.savefig(os.path.join(config.IMAGE_DIR, "fig_scatter.png"), dpi=150)
    plt.close()

    # 图 4：字段完整率柱状图
    plt.figure(figsize=(9, 5))
    names = list(comp.keys()); vals = list(comp.values())
    plt.bar(names, vals, color="#54A24B")
    plt.ylim(0, 110)
    plt.title("字段完整率")
    plt.ylabel("完整率(%)")
    plt.xticks(rotation=45, ha="right")
    for i, v in enumerate(vals):
        plt.text(i, v + 1, f"{v}%", ha="center", fontsize=8)
    plt.tight_layout()
    plt.savefig(os.path.join(config.IMAGE_DIR, "fig_completeness.png"), dpi=150)
    plt.close()

    print(f"\n[完成] 已生成 {len(os.listdir(config.IMAGE_DIR))} 张图表到 images/")

    # 输出统计摘要 JSON，供论文引用
    summary = {
        "raw_total": raw_total, "unique_bvid": unique_bvid,
        "dedupe_rate": dedupe_rate, "completeness": comp,
        "source_dist": {k: int(v) for k, v in df["source"].value_counts().items()},
    }
    with open(os.path.join(config.DATA_DIR, "summary.json"), "w",
              encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
