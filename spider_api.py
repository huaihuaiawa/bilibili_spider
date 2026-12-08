# -*- coding: utf-8 -*-
"""
spider_api.py —— Ajax / API 异步接口爬虫（含反爬应对）
====================================================================
演示内容（对应论文 三.1 章节）：
1. 通过浏览器开发者工具 Network 抓包，定位 B 站网页端 JSON 接口；
2. 解析 JSON 提取目标字段（标题 / UP 主 / 播放 / 弹幕 / 评论 / 收藏 / 投币 / 点赞）；
3. 反爬应对：
     * 请求头伪装（User-Agent / Referer / Accept）
     * 请求限速（REQUEST_DELAY）
     * 异常重试（超时 / 429 / 非 200）
     * 遵守 robots 与频率限制（合法合规）

接口说明：
    GET /x/web-interface/popular?ps=50&pn=1      热门视频（分页）
    GET /x/web-interface/ranking/v2?rid=0&type=all  全站排行榜

运行：python spider_api.py

注意：本项目仅作学习用途，请遵守 B 站 robots 协议与用户协议，控制请求频率，
     严禁商业用途及大规模采集。
"""

import json
import time

import requests

import config
import storage


def request_json(url, params=None, retry=config.MAX_RETRY):
    """请求 JSON 接口，带 UA/Referer 伪装、限速、重试。"""
    for i in range(1, retry + 1):
        try:
            resp = requests.get(url, headers=config.HEADERS,
                                params=params, timeout=config.TIMEOUT)
            if resp.status_code == 200:
                data = resp.json()
                # B 站接口用 code 表示业务状态，0 为成功，-412 为风控拦截
                if data.get("code") == 0:
                    return data
                print(f"  [!] 接口 code={data.get('code')} "
                      f"message={data.get('message')}")
                if data.get("code") == -412:  # 触发风控，延长等待
                    time.sleep(config.REQUEST_DELAY * 3 * i)
            else:
                print(f"  [!] HTTP {resp.status_code}")
        except requests.exceptions.Timeout:
            print(f"  [!] 超时，第 {i} 次重试")
        except requests.exceptions.RequestException as e:
            print(f"  [!] 请求异常 {e}，第 {i} 次重试")
        except json.JSONDecodeError:
            print(f"  [!] JSON 解析失败，第 {i} 次重试")
        time.sleep(config.REQUEST_DELAY * i)
    return None


def parse_video(item, source):
    """把接口返回的 item 归一化为标准字段。"""
    stat = item.get("stat") or {}
    owner = item.get("owner") or {}
    return {
        "bvid": item.get("bvid"),
        "title": item.get("title"),
        "owner": owner.get("name"),
        "mid": owner.get("mid"),
        "tname": item.get("tname"),
        "pubdate": item.get("pubdate"),
        "duration": item.get("duration"),
        "view": stat.get("view"),
        "danmaku": stat.get("danmaku"),
        "reply": stat.get("reply"),
        "favorite": stat.get("favorite"),
        "coin": stat.get("coin"),
        "like": stat.get("like"),
        "share": stat.get("share"),
        "pic": item.get("pic"),
        "source": source,
    }


def crawl_popular(pages=config.POPULAR_PAGES, size=config.PAGE_SIZE):
    """爬取热门视频（分页）。"""
    rows = []
    for pn in range(1, pages + 1):
        data = request_json(config.API_POPULAR,
                            params={"ps": size, "pn": pn})
        if not data:
            continue
        items = (data.get("data") or {}).get("list") or []
        for it in items:
            rows.append(parse_video(it, "popular"))
        print(f"[popular] 第 {pn} 页获取 {len(items)} 条")
        time.sleep(config.REQUEST_DELAY)
    return rows


def crawl_ranking(rid=config.RANKING_RID, rtype=config.RANKING_TYPE):
    """爬取全站排行榜（单次返回，最多约 100 条）。"""
    data = request_json(config.API_RANKING,
                        params={"rid": rid, "type": rtype})
    if not data:
        return []
    items = (data.get("data") or {}).get("list") or []
    rows = [parse_video(it, "ranking") for it in items]
    print(f"[ranking] 获取 {len(rows)} 条")
    return rows


def main():
    print("=" * 60)
    print("Ajax/API 接口爬虫：B 站热门 + 全站排行榜")
    print("=" * 60)

    popular = crawl_popular()
    ranking = crawl_ranking()

    # 合并 + 去重（同一视频可能同时出现在热门与排行榜）
    all_rows = storage.dedupe(popular + ranking, key="bvid")
    print(f"\n合并去重后共 {len(all_rows)} 条（热门 {len(popular)} + "
          f"排行榜 {len(ranking)}）")

    # 落盘：热门、排行榜各存一份，合并去重后存 JSON
    storage.save_csv(popular, config.CSV_POPULAR)
    storage.save_csv(ranking, config.CSV_RANKING)
    storage.save_json(all_rows, config.JSON_ALL)

    # MongoDB（可选，未启动则跳过）
    try:
        m = storage.MongoStorage()
        m.upsert_many(all_rows)
        m.close()
    except Exception as e:
        print("[MongoDB] 跳过（未启动服务）:", e)

    print("\n[完成] 数据已保存到 data/ 目录")


if __name__ == "__main__":
    main()
