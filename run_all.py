# -*- coding: utf-8 -*-
"""
run_all.py —— 一键运行入口
====================================================================
按顺序执行：静态页面解析 -> API 采集 -> 数据统计与可视化。

运行：python run_all.py

注意：本项目仅作学习用途（课程教学演示），请遵守 B 站 robots 协议与用户协议，
     严禁商业用途及高频、大规模采集。
"""

import spider_requests
import spider_api
import analyze


def main():
    print("\n########## 第 1 步：静态网页解析（requests + XPath/BS/正则） ##########")
    spider_requests.main()

    print("\n########## 第 2 步：Ajax/API 接口采集（含反爬应对） ##########")
    spider_api.main()

    print("\n########## 第 3 步：数据统计与可视化 ##########")
    analyze.main()

    print("\n全部完成！结果见 data/ 与 images/ 目录。")


if __name__ == "__main__":
    main()
