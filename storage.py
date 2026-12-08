# -*- coding: utf-8 -*-
"""
storage.py —— 数据存储层
====================================================
提供两种落盘方式：
1. CSV / JSON 文件存储（默认，无需额外服务，开箱即用）；
2. MongoDB 存储方案（集合设计 + PyMongo 操作，论文"数据存储"章节对应）。

统一字段 Schema（字段名、含义）：
    bvid      视频编号（唯一标识，用于去重）
    title     视频标题
    owner     UP 主昵称
    mid       UP 主 ID
    tname     一级分区名
    pubdate   发布时间（Unix 时间戳，秒）
    duration  时长（秒）
    view      播放量
    danmaku   弹幕数
    reply     评论数
    favorite  收藏数
    coin      投币数
    like      点赞数
    share     分享数
    pic       封面图 URL
    source    数据来源（popular / ranking / page）
"""

import csv
import json
import os
from datetime import datetime

import config

# 统一字段顺序（CSV 表头）
FIELDS = [
    "bvid", "title", "owner", "mid", "tname", "pubdate", "duration",
    "view", "danmaku", "reply", "favorite", "coin", "like", "share",
    "pic", "source",
]


def normalize(item: dict) -> dict:
    """把不同接口返回的字段统一成标准 Schema，缺失字段填 None。"""
    row = {}
    for f in FIELDS:
        row[f] = item.get(f)
    # 时间戳 -> 可读时间，便于展示
    if row.get("pubdate"):
        try:
            row["pubdate_str"] = datetime.fromtimestamp(
                int(row["pubdate"])).strftime("%Y-%m-%d %H:%M:%S")
        except Exception:
            row["pubdate_str"] = None
    return row


def save_csv(rows, path):
    """保存为 CSV（UTF-8 带 BOM，Excel 打开不乱码）。"""
    cols = FIELDS + ["pubdate_str"]
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        writer.writeheader()
        for r in rows:
            writer.writerow(normalize(r))
    print(f"[CSV] 已保存 {len(rows)} 条 -> {path}")


def save_json(rows, path):
    """保存为 JSON（UTF-8）。"""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)
    print(f"[JSON] 已保存 {len(rows)} 条 -> {path}")


def dedupe(rows, key="bvid"):
    """按指定字段去重，保留首次出现的记录。"""
    seen = set()
    result = []
    for r in rows:
        k = r.get(key)
        if k is None or k in seen:
            continue
        seen.add(k)
        result.append(r)
    return result


# ============================================================
#  MongoDB 存储方案（论文 二.2 章节对应，需先启动 MongoDB）
#  启动方式（Docker）：docker run -d -p 27017:27017 --name mongo mongo:6
# ============================================================
class MongoStorage:
    """MongoDB 集合设计与 PyMongo 操作封装。

    集合设计：
        db = bilibili
        collection = videos
        字段与 CSV Schema 一致，另加：
            _id         使用 bvid 作为主键（天然去重，upsert 幂等）
            create_time 入库时间
        索引：
            bvid     唯一索引（去重）
            view     降序索引（按播放量排序查询）
            tname    普通索引（按分区聚合统计）
    """

    def __init__(self, host="localhost", port=27017, db="bilibili", col="videos"):
        import pymongo
        self.client = pymongo.MongoClient(host, port)
        self.col = self.client[db][col]
        # 建唯一索引，保证 bvid 去重
        self.col.create_index([("bvid", pymongo.ASCENDING)], unique=True)
        self.col.create_index([("view", pymongo.DESCENDING)])
        self.col.create_index([("tname", pymongo.ASCENDING)])

    def upsert_many(self, rows):
        """批量插入，以 bvid 为键去重（upsert 幂等，支持增量爬取）。"""
        from pymongo import UpdateOne
        ops = []
        for r in rows:
            doc = normalize(r)
            doc["create_time"] = datetime.utcnow()
            ops.append(UpdateOne({"bvid": doc["bvid"]},
                                 {"$set": doc}, upsert=True))
        if ops:
            res = self.col.bulk_write(ops)
            print(f"[MongoDB] upsert {res.upserted_count} 新增, "
                  f"{res.modified_count} 更新")

    def close(self):
        self.client.close()


if __name__ == "__main__":
    # 演示：MongoDB 方案用法（未启动 MongoDB 时会抛异常，可忽略）
    try:
        m = MongoStorage()
        print("[MongoDB] 连接成功，集合：", m.col.full_name)
        m.close()
    except Exception as e:
        print("[MongoDB] 未启动或连接失败（不影响 CSV/JSON 存储）:", e)
