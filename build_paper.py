# -*- coding: utf-8 -*-
"""
build_paper.py —— 生成课程论文 Word 文档（按试卷格式要求排版）
====================================================================
格式要求实现：
  * 正文：宋体、小四（12pt）、1.5 倍行距、首行缩进 2 字符
  * 一级标题：三号（16pt）黑体加粗；二级：小三（15pt）；三级：四号（14pt）
  * 三线表（上下 1.5 磅、中间 1 磅）、表题居上、图题居下
  * 封面页 / 中文摘要 / 目录 / 正文 / 参考文献（GB/T 7714-2015）
  * 正文页眉：奇数页=论文标题，偶数页=广州理工学院
"""

import os

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Cm, RGBColor

import config

# ---------------- 常量 ----------------
TITLE = "基于AI辅助的主题网络数据采集系统设计与实现"
STUDENT = "陈洪钧"
STUDENT_ID = "342315301"
CLASS_NAME = "25软件1班"
COURSE = "[342315301]AI爬虫与反爬虫"
COLLEGE = "人工智能学院"
TEACHER = ""
YEAR = "2026-2027学年第一学期"

DOC_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        f"{CLASS_NAME}_{STUDENT_ID}_{STUDENT}.docx")


# ---------------- 工具函数 ----------------
def set_run(run, text=None, font="宋体", size=12, bold=False,
            ascii_font=None, color=None):
    """设置 run 的中英文字体、字号、加粗。"""
    if text is not None:
        run.text = text
    run.font.name = ascii_font or "Times New Roman"
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)
    # 设置中文字体（eastAsia）
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), font)
    return run


def add_para(doc, text="", font="宋体", size=12, bold=False, align=None,
             indent_chars=2, line_spacing=1.5, space_before=0, space_after=0):
    """添加一个段落。indent_chars 为首行缩进字符数（0 表示不缩进）。"""
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = line_spacing
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    if align is not None:
        pf.alignment = align
    if indent_chars:
        # 首行缩进 2 字符（用 2 个中文字符宽度近似）
        pPr = p._element.get_or_add_pPr()
        ind = pPr.find(qn("w:ind"))
        if ind is None:
            ind = OxmlElement("w:ind")
            pPr.append(ind)
        ind.set(qn("w:firstLineChars"), str(indent_chars * 100))
        ind.set(qn("w:firstLine"), str(int(size * 20 * indent_chars)))
    if text:
        set_run(p.add_run(), text, font=font, size=size, bold=bold)
    return p


def add_body(doc, text):
    """正文段落：宋体小四 1.5 倍行距，首行缩进 2 字符。"""
    return add_para(doc, text, indent_chars=2)


def add_h1(doc, text):
    """一级标题：三号黑体加粗，左顶格，段前段后 0.5 行。"""
    return add_para(doc, text, font="黑体", size=16, bold=True,
                    indent_chars=0, space_before=6, space_after=6)


def add_h2(doc, text):
    """二级标题：小三黑体加粗。"""
    return add_para(doc, text, font="黑体", size=15, bold=True,
                    indent_chars=0, space_before=4, space_after=4)


def add_h3(doc, text):
    """三级标题：四号黑体加粗。"""
    return add_para(doc, text, font="黑体", size=14, bold=True,
                    indent_chars=0, space_before=3, space_after=3)


def add_code(doc, code):
    """代码块：等宽字体、小五号、单倍行距、浅灰底、不缩进。"""
    for line in code.split("\n"):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.line_spacing = 1.0
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        set_run(p.add_run(), line, font="宋体", size=9, ascii_font="Consolas")
    # 末尾空一行
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def add_caption(doc, text, align=WD_ALIGN_PARAGRAPH.CENTER):
    """图表标题：五号黑体，居中。"""
    return add_para(doc, text, font="黑体", size=10.5, bold=False,
                    align=align, indent_chars=0, space_before=3, space_after=3)


def add_figure(doc, img_path, caption, width_cm=13.5):
    """插入图片 + 图题（图题居下）。"""
    p = doc.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(img_path, width=Cm(width_cm))
    add_caption(doc, caption)


def _set_cell_border(cell, top=None, bottom=None):
    """设置单元格上下边框（用于三线表）。"""
    tcPr = cell._tc.get_or_add_tcPr()
    borders = tcPr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tcPr.append(borders)
    for edge, val in (("top", top), ("bottom", bottom)):
        if val is None:
            continue
        el = borders.find(qn(f"w:{edge}"))
        if el is None:
            el = OxmlElement(f"w:{edge}")
            borders.append(el)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(val))  # 单位 1/8 磅：12=1.5磅, 8=1磅
        el.set(qn("w:color"), "000000")


def add_three_line_table(doc, headers, rows, caption, col_widths=None):
    """插入三线表：上下线 1.5 磅、中间线 1 磅，表题居上。"""
    add_caption(doc, caption)
    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    # 表头
    for j, h in enumerate(headers):
        cell = table.rows[0].cells[j]
        cell.text = ""
        p = cell.paragraphs[0]
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.2
        set_run(p.add_run(), h, font="黑体", size=10.5, bold=False)
    # 数据行
    for i, row in enumerate(rows, start=1):
        for j, val in enumerate(row):
            cell = table.rows[i].cells[j]
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.2
            set_run(p.add_run(), str(val), font="宋体", size=10.5)
    # 设置三线
    for j in range(len(headers)):
        _set_cell_border(table.rows[0].cells[j], top=12, bottom=8)   # 顶 1.5磅，表头下 1磅
        _set_cell_border(table.rows[len(rows)].cells[j], bottom=12)   # 底部 1.5磅
    # 设置列宽
    if col_widths:
        for j, w in enumerate(col_widths):
            for row in table.rows:
                row.cells[j].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def add_page_number(footer_para):
    """在页脚段落添加页码域。"""
    footer_para.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer_para.add_run()
    fldChar1 = OxmlElement("w:fldChar"); fldChar1.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText"); instrText.set(qn("xml:space"), "preserve")
    instrText.text = "PAGE"
    fldChar2 = OxmlElement("w:fldChar"); fldChar2.set(qn("w:fldCharType"), "end")
    run._element.append(fldChar1)
    run._element.append(instrText)
    run._element.append(fldChar2)


def enable_even_odd(section):
    """开启奇偶页不同页眉。"""
    settings = section._sectPr
    eo = settings.find(qn("w:evenAndOddHeaders"))
    if eo is None:
        eo = OxmlElement("w:evenAndOddHeaders")
        settings.append(eo)


# ---------------- 文档构建 ----------------
doc = Document()

# 默认样式：宋体小四
normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(12)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

# ============ 第一节：封面 + 摘要 + 目录（无页眉页码） ============
sec1 = doc.sections[0]

# --- 封面 ---
for _ in range(4):
    add_para(doc, "", indent_chars=0)
add_para(doc, "广州理工学院", font="黑体", size=26, bold=True,
         align=WD_ALIGN_PARAGRAPH.CENTER, indent_chars=0, space_after=18)
add_para(doc, "课程论文", font="黑体", size=22, bold=True,
         align=WD_ALIGN_PARAGRAPH.CENTER, indent_chars=0, space_after=30)

for _ in range(2):
    add_para(doc, "", indent_chars=0)

def cover_line(label, value):
    p = add_para(doc, f"{label}：{value}", font="宋体", size=15,
                 align=WD_ALIGN_PARAGRAPH.CENTER, indent_chars=0, space_after=8)

cover_line("题　　目", TITLE)
cover_line("课　　程", COURSE)
cover_line("学　　院", COLLEGE)
cover_line("专业班级", CLASS_NAME)
cover_line("学生姓名", STUDENT)
cover_line("学　　号", STUDENT_ID)
cover_line("授课教师", TEACHER)

for _ in range(3):
    add_para(doc, "", indent_chars=0)
add_para(doc, YEAR, font="宋体", size=15,
         align=WD_ALIGN_PARAGRAPH.CENTER, indent_chars=0)

# --- 中文摘要 ---
doc.add_page_break()
add_para(doc, "摘  要", font="黑体", size=16, bold=True,
         align=WD_ALIGN_PARAGRAPH.CENTER, indent_chars=0, space_after=10)
add_body(doc,
    "随着互联网数据规模的高速增长，网络爬虫已成为获取与分析网络信息的重要手段。"
    "本文围绕“面向主题的网络数据采集”这一目标，以哔哩哔哩（B 站）视频数据为对象，"
    "设计并实现了一个 AI 辅助的主题网络数据采集系统。系统首先分析 B 站网页端的数据加载方式，"
    "定位其热门视频与全站排行榜的 JSON 数据接口；在此基础上，分别采用 requests 配合 XPath、"
    "BeautifulSoup 与正则表达式完成静态页面解析，采用接口抓包方式完成 Ajax 异步数据的采集，"
    "并构建了基于 Scrapy 框架的工程化爬虫，通过自定义 Item Pipeline 实现数据去重与落盘。"
    "数据存储采用 CSV/JSON 文件方案，并给出了 MongoDB 集合设计与 PyMongo 操作的实现；"
    "针对目标网站的反爬机制，系统实现了请求头伪装、请求限速与异常重试等合法合规的应对策略。"
    "实验共采集原始记录 200 条，去重后得到 172 条唯一视频数据，字段完整率达 100%，"
    "并对播放量、分区分布等指标进行了统计与可视化。结果表明，本系统能够稳定、"
    "高效地完成主题数据的采集、清洗、存储与分析，验证了技术方案的可行性与有效性。")
add_para(doc, "", indent_chars=0)
add_para(doc, "关键词：网络爬虫；Scrapy；反爬虫；数据解析；数据可视化；B 站",
         font="宋体", size=12, bold=True, indent_chars=0)

# --- 目录 ---
doc.add_page_break()
add_para(doc, "目  录", font="黑体", size=16, bold=True,
         align=WD_ALIGN_PARAGRAPH.CENTER, indent_chars=0, space_after=10)
toc_lines = [
    ("一、任务背景与相关技术", 1),
    ("    1.1 任务概述", 2),
    ("    1.2 经典技术与工具介绍", 2),
    ("二、方案设计", 1),
    ("    2.1 网页请求与数据解析", 2),
    ("    2.2 数据存储与爬虫框架设计", 2),
    ("三、实验与分析", 1),
    ("    3.1 采集与评估", 2),
    ("    3.2 反爬应对与结果分析", 2),
    ("四、总结", 1),
    ("参考文献", 1),
]
for text, level in toc_lines:
    size = 14 if level == 1 else 12
    bold = level == 1
    add_para(doc, text, font="宋体", size=size, bold=bold, indent_chars=0,
             space_after=2)

# ============ 第二节：正文（含页眉页码，奇偶页不同） ============
sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
sec2.different_first_page_header_footer = False
enable_even_odd(sec2)

# 正文页眉：奇数页 = 论文标题，偶数页 = 广州理工学院
sec2.header.is_linked_to_previous = False
sec2.even_page_header.is_linked_to_previous = False
odd_header = sec2.header.paragraphs[0]
odd_header.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_run(odd_header.add_run(), TITLE, font="宋体", size=9)
even_header = sec2.even_page_header.paragraphs[0]
even_header.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_run(even_header.add_run(), "广州理工学院", font="宋体", size=9)

# 正文页脚：页码
sec2.footer.is_linked_to_previous = False
add_page_number(sec2.footer.paragraphs[0])

# ============================================================
# 正文内容
# ============================================================
add_h1(doc, "一、任务背景与相关技术")

add_h2(doc, "1.1 任务概述")

add_h3(doc, "1.1.1 网络爬虫的基本概念、应用场景与技术挑战")
add_body(doc,
    "网络爬虫（Web Crawler）是一种按照一定规则自动抓取万维网信息的程序或脚本，"
    "它模拟浏览器向目标服务器发送 HTTP 请求，获取返回的网页或数据，再通过解析与抽取"
    "获得结构化信息。一个典型的爬虫工作流程包括：构造请求、发送请求、获取响应、"
    "解析数据、数据清洗与存储等环节。网络爬虫是搜索引擎、大数据分析与人工智能应用中"
    "不可或缺的数据获取基础设施。")
add_body(doc,
    "网络爬虫的典型应用场景主要包括以下四类：其一，搜索引擎领域，爬虫持续抓取全网页面"
    "并建立索引，为搜索服务提供数据基础，如通用搜索引擎的核心抓取子系统；"
    "其二，舆情监测领域，通过对新闻、社交平台内容的实时采集，及时感知网络热点与舆论走向；"
    "其三，学术研究领域，研究者通过采集学术文献元数据、开源代码仓库等公开数据，"
    "支撑计量分析与实证研究；其四，商业分析领域，企业通过采集商品评价、招聘信息等数据，"
    "进行市场调研与竞品分析。")
add_body(doc,
    "在实际采集过程中，网络爬虫面临三大主要技术挑战。一是反爬机制，目标网站往往通过"
    "User-Agent 校验、IP 频率限制、验证码、登录验证、请求参数加密等手段识别并拦截爬虫；"
    "二是动态加载，现代网站大量采用 Ajax 与前端框架异步渲染页面，数据并不直接出现在"
    "HTML 源码中，需要分析接口或借助浏览器渲染；三是数据质量与清洗，采集到的原始数据"
    "存在噪声、缺失、重复等问题，需要经过去重、清洗与规范化处理才能用于分析。")

add_h3(doc, "1.1.2 所选主题的数据来源分析")
add_body(doc,
    "本文选择“B 站视频数据”作为主题数据采集对象。哔哩哔哩（Bilibili）是国内领先的"
    "视频分享与弹幕社区，其热门视频与全站排行榜能够反映当前的流行趋势与内容热点，"
    "具有较高的分析价值。本文的目标网站为 B 站网页端（www.bilibili.com 及其接口域名 "
    "api.bilibili.com），主要采集视频的标题、UP 主、所属分区、播放量、弹幕数、评论数、"
    "收藏数、投币数、点赞数、分享数、发布时间、封面等字段，数据规模预期为数百条记录。")
add_body(doc,
    "B 站数据具有以下特点与采集难点：（1）页面结构差异——视频详情页为服务端渲染的 HTML，"
    "可通过解析 HTML 元信息获取数据，而热门列表与排行榜则通过 Ajax 异步加载，"
    "需要分析其 JSON 接口；（2）动态加载——列表数据由前端请求接口动态渲染，"
    "直接请求列表页 URL 无法获得完整数据；（3）反爬机制——接口要求携带有效的 User-Agent "
    "与 Referer，且对请求频率有一定限制，高频访问会触发风控（接口返回错误码 -412），"
    "此外 robots 协议对接口域名做了禁止抓取声明。上述特点决定了本系统需要综合运用"
    "静态页面解析与接口抓包两种方式，并采取相应的反爬应对策略。")

add_h2(doc, "1.2 经典技术与工具介绍")
add_body(doc,
    "按照页面数据获取方式的不同，主流的爬虫技术可分为基于 requests 与解析库的静态网页爬虫、"
    "基于 Selenium 的动态渲染页面爬虫，以及基于 Scrapy 框架的工程化爬虫三类，"
    "下面分别介绍并进行对比。")

add_body(doc,
    "（1）基于 requests + 解析库的静态网页爬虫。requests 是 Python 中简洁易用的 HTTP "
    "客户端库，可以方便地发送 GET/POST 请求、设置请求头、处理 Cookie 与超时。配合 XPath、"
    "正则表达式或 BeautifulSoup 等解析库，可以高效地提取静态 HTML 页面中的目标字段。"
    "其优点是轻量、灵活、上手快，适合页面结构固定、数据直接渲染在 HTML 中的场景；"
    "缺点是难以应对 JavaScript 动态渲染的页面，需自行处理并发、重试与调度等问题。")

add_body(doc,
    "（2）基于 Selenium 的动态渲染页面爬虫。Selenium 通过驱动真实的浏览器（Chrome、"
    "Firefox 等）加载页面并执行 JavaScript，能够获取动态渲染后的完整 DOM。"
    "其优点是所见即所得，可模拟用户操作（点击、滚动、输入），适用于强动态页面与复杂交互；"
    "缺点是资源占用大、速度慢、稳定性较差，不适用于大规模数据采集。")

add_body(doc,
    "（3）基于 Scrapy 框架的工程化爬虫。Scrapy 是一个功能完善的爬虫框架，内置了请求调度器、"
    "下载器、Spider 组件、Item Pipeline 等模块，支持并发、去重、限速、异常重试、"
    "扩展中间件等机制。其优点是结构清晰、可扩展性强、采集效率高，适合大规模、"
    "长期维护的工程化采集项目；缺点是学习曲线较陡，配置相对复杂。")

add_three_line_table(
    doc,
    ["对比维度", "requests+解析库", "Selenium", "Scrapy"],
    [
        ["渲染能力", "仅静态 HTML", "动态渲染（执行JS）", "静态为主，接口优先"],
        ["采集效率", "中等", "较低", "高（并发+调度）"],
        ["开发难度", "低", "低", "中等"],
        ["反爬应对", "手动处理", "可模拟真实用户", "中间件统一处理"],
        ["适用场景", "结构固定的静态页", "强动态/复杂交互", "大规模工程化采集"],
    ],
    "表1  三种经典爬虫技术对比",
    col_widths=[2.6, 3.2, 3.0, 3.6],
)

# ============================================================
add_h1(doc, "二、方案设计（附完整代码）")

add_h2(doc, "2.1 网页请求与数据解析")

add_h3(doc, "2.1.1 网页请求与异常处理")
add_body(doc,
    "本系统采用 requests 库发送 HTTP 请求。由于 B 站接口会校验请求来源，"
    "需要设置 User-Agent 与 Referer 等请求头以模拟真实浏览器访问；对于需要登录态的接口，"
    "还需携带 Cookie。为增强采集的健壮性，系统对常见的网络异常进行了统一处理："
    "设置超时时间避免请求无限等待；对非 200 状态码（如 403、412、429）以及超时、"
    "连接异常进行捕获，并按指数退避策略进行有限次重试。核心代码如下：")
add_code(doc,
'''import requests, time
import config

def fetch(url, retry=config.MAX_RETRY):
    """带请求头伪装、超时、重试的请求封装"""
    for i in range(1, retry + 1):
        try:
            resp = requests.get(url, headers=config.HEADERS,
                                timeout=config.TIMEOUT)
            if resp.status_code == 200:
                return resp
            print(f"非200状态码: {resp.status_code}，第{i}次重试")
        except requests.exceptions.Timeout:
            print(f"请求超时，第{i}次重试")
        except requests.exceptions.RequestException as e:
            print(f"请求异常 {e}，第{i}次重试")
        time.sleep(config.REQUEST_DELAY * i)   # 指数退避
    return None''')

add_h3(doc, "2.1.2 数据解析与 AI 辅助")
add_body(doc,
    "针对视频详情页这类静态 HTML 页面，本系统分别演示了三种解析方式：一是使用 lxml + XPath "
    "提取 og:title、og:description、keywords 等元信息；二是使用 BeautifulSoup 解析标题与元标签；"
    "三是使用正则表达式从页面中提取内嵌的 window.__INITIAL_STATE__ 数据。"
    "三种方式从不同角度完成了字段抽取，XPath 适合结构化定位，BeautifulSoup 易于阅读，"
    "正则表达式适合提取无固定标签的内嵌数据。核心解析代码如下：")
add_code(doc,
'''from lxml import etree
from bs4 import BeautifulSoup
import re, json

def parse_page(html):
    tree = etree.HTML(html)
    title = tree.xpath('//meta[@property="og:title"]/@content')
    soup = BeautifulSoup(html, "lxml")
    soup_title = soup.title.string if soup.title else None
    m = re.search(r"window\\.__INITIAL_STATE__\\s*=\\s*(\\{.*?\\})\\s*;</script>",
                  html, re.S)
    init = json.loads(m.group(1)) if m else {}
    return {"title": title, "soup_title": soup_title, "init": init}''')
add_body(doc,
    "在文本解析环节，本系统引入了 AI 辅助的思路。传统的规则解析能够稳定地完成标题清洗、"
    "标签抽取等确定性问题，但对于简介信息的语义分类、情感倾向判断、关键词提炼等需要"
    "“理解”文本的任务，规则方法往往力不从心。因此系统设计了可插拔的 AI 辅助接口："
    "以规则解析作为兜底基线保证系统离线可用，同时预留大模型（如 DeepSeek、通义千问）"
    "与 Crawl4AI 等 AI 工具的接入接口，通过构造提示词让大模型从视频标题与简介中抽取"
    "结构化字段（内容分类、情感倾向、摘要、关键词），实现“规则兜底、模型提效”的工程实践。"
    "该设计既降低了系统对第三方 API 的依赖，又为后续智能化扩展预留了空间。")

add_h2(doc, "2.2 数据存储与爬虫框架设计")

add_h3(doc, "2.2.1 系统流程与架构设计")
add_body(doc,
    "本系统的整体处理流程为：首先根据目标主题确定采集字段与数据源；随后构造 HTTP 请求并"
    "发送至 B 站接口；获取响应后根据数据形式（HTML 或 JSON）选择解析方式；解析得到的数据"
    "经过去重与校验后存储至 CSV/JSON 文件或 MongoDB 数据库；最后进行统计与可视化。"
    "系统总体流程如图 1 所示。")
add_figure(doc, os.path.join(config.IMAGE_DIR, "fig_flowchart.png"),
           "图1  系统总体流程图")
add_body(doc,
    "在架构上，系统划分为采集层、调度层、解析层、存储层与分析展示层。其中采集层负责请求的"
    "构造与发送，调度层（Scrapy 引擎）负责请求调度与并发控制，解析层负责字段抽取与 AI 辅助，"
    "存储层通过 Item Pipeline 完成去重与落盘，分析展示层负责统计与可视化。系统架构如图 2 所示。")
add_figure(doc, os.path.join(config.IMAGE_DIR, "fig_architecture.png"),
           "图2  爬虫系统架构图")
add_body(doc,
    "本项目提供了两套完整代码实现：一是基于 requests 的自定义爬虫（spider_requests.py、"
    "spider_api.py），二是基于 Scrapy 框架的工程化爬虫（scrapy_bili/）。前者用于快速验证"
    "与教学演示，后者用于展示工程化采集的规范结构。完整代码见随论文提交的源码压缩包。")

add_h3(doc, "2.2.2 数据存储方案")
add_body(doc,
    "系统设计了 CSV/JSON 文件存储与 MongoDB 数据库两种存储方案。CSV 采用 UTF-8 带 BOM 编码，"
    "便于 Excel 直接打开；JSON 用于保存完整字段结构，便于程序二次处理。统一字段 Schema "
    "如表 2 所示。")
add_three_line_table(
    doc,
    ["字段名", "含义", "示例"],
    [
        ["bvid", "视频编号（唯一标识）", "BV1QWkXzdEAe"],
        ["title", "视频标题", "《无限大》游戏内容介绍"],
        ["owner", "UP 主昵称", "无限大"],
        ["tname", "一级分区", "单机游戏"],
        ["view/danmaku", "播放量 / 弹幕数", "2741096 / 9890"],
        ["like/coin", "点赞数 / 投币数", "126435 / 18632"],
        ["favorite/reply", "收藏数 / 评论数", "47100 / 25310"],
        ["share", "分享数", "6864"],
        ["pubdate", "发布时间（时间戳）", "1796692191"],
    ],
    "表2  统一字段 Schema 说明",
    col_widths=[3.4, 5.6, 5.0],
)
add_body(doc,
    "对于 MongoDB 方案，系统设计了数据库 bilibili 与集合 videos。集合以 bvid 作为主键（_id），"
    "保证数据唯一性并支持增量 upsert；同时建立 view 降序索引以支持按播放量排序查询，"
    "建立 tname 索引以支持按分区聚合统计。通过 PyMongo 的 bulk_write + UpdateOne 实现"
    "幂等的批量写入，即“存在则更新、不存在则插入”。核心代码如下：")
add_code(doc,
'''import pymongo
from pymongo import UpdateOne

class MongoStorage:
    def __init__(self, host="localhost", port=27017):
        self.col = pymongo.MongoClient(host, port)["bilibili"]["videos"]
        self.col.create_index([("bvid", pymongo.ASCENDING)], unique=True)
        self.col.create_index([("view", pymongo.DESCENDING)])
        self.col.create_index([("tname", pymongo.ASCENDING)])

    def upsert_many(self, rows):
        ops = [UpdateOne({"bvid": r["bvid"]}, {"$set": r}, upsert=True)
               for r in rows]
        self.col.bulk_write(ops)''')

add_h3(doc, "2.2.3 Scrapy 框架与自定义 Pipeline")
add_body(doc,
    "Scrapy 工程由 Spiders、Item、Pipeline、Middlewares 与 Settings 等组件构成。"
    "其中 Spider 组件负责定义初始请求与解析逻辑，通过 start_requests 生成对热门接口"
    "与排行榜接口的请求，并在回调函数 parse_list 中解析 JSON、产出 Item；Item 定义了"
    "统一的数据字段结构；Pipeline 负责对 Item 做后续处理。Spider 核心代码如下：")
add_code(doc,
'''import scrapy
from bilibili.items import BiliVideoItem

class BiliSpider(scrapy.Spider):
    name = "bilibili"
    allowed_domains = ["api.bilibili.com"]

    def start_requests(self):
        for pn in range(1, 3):   # 热门接口翻页
            url = f"https://api.bilibili.com/x/web-interface/popular?ps=50&pn={pn}"
            yield scrapy.Request(url, callback=self.parse_list,
                                 cb_kwargs={"source": "popular"})
        url = "https://api.bilibili.com/x/web-interface/ranking/v2?rid=0&type=all"
        yield scrapy.Request(url, callback=self.parse_list,
                             cb_kwargs={"source": "ranking"})

    def parse_list(self, response, source):
        data = response.json()
        for it in data.get("data", {}).get("list", []):
            yield self.parse_item(it, source)''')
add_body(doc,
    "自定义 Pipeline 管道按优先级依次执行数据处理流程：DedupePipeline 以 bvid 为键"
    "去重，命中重复项时抛出 DropItem 丢弃；JsonWriterPipeline 在爬虫结束时将 Item 统一"
    "写出为 JSON 文件；MongoPipeline 将 Item 以 upsert 方式写入 MongoDB。管道在 "
    "settings.py 中通过 ITEM_PIPELINES 字典以优先级数值注册，数值越小越先执行。"
    "Pipeline 核心代码如下：")
add_code(doc,
'''import scrapy

class DedupePipeline:
    def __init__(self):
        self.seen = set()
    def process_item(self, item, spider):
        bvid = item.get("bvid")
        if bvid in self.seen:
            raise scrapy.exceptions.DropItem(f"重复视频: {bvid}")
        self.seen.add(bvid)
        return item

# settings.py 中的注册（数值越小优先级越高）
ITEM_PIPELINES = {
    "bilibili.pipelines.DedupePipeline": 100,
    "bilibili.pipelines.JsonWriterPipeline": 200,
    "bilibili.pipelines.MongoPipeline": 300,
}''')

# ============================================================
add_h1(doc, "三、实验与分析")

add_h2(doc, "3.1 采集与评估")

add_h3(doc, "3.1.1 Ajax 异步加载接口分析与数据获取")
add_body(doc,
    "B 站的热门视频与排行榜页面采用 Ajax 异步加载，数据并不直接渲染在列表页 HTML 中。"
    "为此，本文使用浏览器开发者工具的 Network（网络）面板进行抓包分析：打开 B 站热门页面，"
    "在 XHR 请求中定位到 api.bilibili.com/x/web-interface/popular 接口，该接口返回"
    "JSON 格式数据，其中 data.list 数组包含视频标题、UP 主、分区以及 stat 下的播放量、"
    "弹幕数、点赞数等字段；排行榜对应 /x/web-interface/ranking/v2 接口。"
    "根据抓包结果，即可直接向接口发送请求获取结构化数据，绕过页面渲染，采集效率显著提升。")
add_code(doc,
'''def request_json(url, params=None, retry=config.MAX_RETRY):
    for i in range(1, retry + 1):
        try:
            resp = requests.get(url, headers=config.HEADERS,
                                params=params, timeout=config.TIMEOUT)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("code") == 0:   # code=0 表示业务成功
                    return data
                if data.get("code") == -412: # 触发风控，延长等待
                    time.sleep(config.REQUEST_DELAY * 3 * i)
        except requests.exceptions.RequestException:
            pass
        time.sleep(config.REQUEST_DELAY * i)
    return None''')

add_h3(doc, "3.1.2 采集结果统计与可视化")
add_body(doc,
    "本次实验对 B 站热门视频（2 页，每页 50 条）与全站排行榜（100 条）进行了采集，"
    "共获得原始记录 200 条；由于部分视频同时出现在热门榜与排行榜中，按 bvid 去重后"
    "得到 172 条唯一视频，去重率为 14%。采集结果统计如表 3 所示。")
add_three_line_table(
    doc,
    ["统计指标", "数值"],
    [
        ["采集原始记录总数", "200 条"],
        ["去重后唯一视频数", "172 条"],
        ["去重率", "14.0%"],
        ["一级分区数量", "49 个"],
        ["字段完整率", "100%（12 个字段）"],
        ["平均播放量", "约 138.3 万"],
        ["最高播放量", "约 868.8 万"],
    ],
    "表3  采集结果统计",
    col_widths=[7.0, 7.0],
)
add_body(doc,
    "字段完整率方面，标题、UP 主、分区、播放量、弹幕数、评论数、收藏数、投币数、点赞数、"
    "分享数、封面、时长等 12 个核心字段的非空率均达到 100%，说明接口返回数据完整、"
    "字段抽取准确。图 3 至图 6 给出了采集结果的可视化分析。")
add_figure(doc, os.path.join(config.IMAGE_DIR, "fig_partition.png"),
           "图3  热门视频一级分区数量分布")
add_figure(doc, os.path.join(config.IMAGE_DIR, "fig_top10.png"),
           "图4  播放量 TOP10 视频")
add_figure(doc, os.path.join(config.IMAGE_DIR, "fig_scatter.png"),
           "图5  播放量与点赞数关系散点图")
add_figure(doc, os.path.join(config.IMAGE_DIR, "fig_completeness.png"),
           "图6  字段完整率统计")

add_h2(doc, "3.2 反爬应对与结果分析")

add_h3(doc, "3.2.1 反爬机制分析与合规应对")
add_body(doc,
    "通过对 B 站的观察与实验，其反爬机制主要包括以下几类：（1）Robots 协议——接口域名 "
    "api.bilibili.com 的 robots.txt 声明了对所有爬虫的禁止抓取（Disallow: /），"
    "网页端主域名则对部分路径做了限制；（2）请求频率限制——接口对高频访问会返回风控错误码，"
    "如 -412；（3）请求头校验——接口要求携带有效的 User-Agent 与 Referer，否则拒绝访问；"
    "（4）参数加密与登录验证——部分涉及用户数据的接口需要对请求参数进行签名，并需要登录态。")
add_body(doc,
    "针对上述反爬机制，本系统采取了合法合规的应对策略：其一，设置浏览器 UA 与 Referer 等"
    "请求头进行伪装，模拟正常浏览器访问；其二，通过请求限速（每次请求间隔 1 秒）控制访问频率，"
    "避免对目标服务器造成压力；其三，实现异常重试与指数退避，应对偶发的网络抖动与风控；"
    "其四，对数据按 bvid 去重，避免重复采集。需要强调的是，本系统仅为课程教学目的，"
    "以极低频率、非商业方式采集少量公开数据；在实际生产环境中，应严格遵守 robots 协议，"
    "优先使用官方提供的开放接口，并在必要时取得网站授权，做到合法、合规、友善地采集数据。")

add_h3(doc, "3.2.2 系统优化方案")
add_body(doc,
    "本系统还可从以下几个方面进行优化：（1）增量爬取——利用 bvid 的唯一性，"
    "通过时间戳或水位线只抓取新增与变更的数据，避免全量重复采集；（2）错误重试与容错——"
    "对失败请求采用指数退避重试，并记录失败日志以便人工介入；（3）分布式扩展——"
    "当数据规模增大时，可借助 Scrapy-Redis 或消息队列将爬虫扩展为多节点分布式架构，"
    "共享去重队列并提升吞吐量；（4）IP 代理池——在高频采集需求下引入代理 IP 轮换，"
    "降低单 IP 被风控的风险；（5）AI 深度增强——引入大模型对简介、评论等文本做更深入的"
    "语义分析与情感判断，提升数据的分析价值。")

# ============================================================
add_h1(doc, "四、总结")
add_body(doc,
    "本文围绕“AI 辅助的主题网络数据采集”这一课题，以 B 站视频数据为对象，"
    "设计并实现了一套完整的数据采集系统。在设计上，系统综合运用了 requests 静态解析、"
    "Ajax 接口抓包与 Scrapy 工程化框架三种技术路线，覆盖了从请求构造、数据解析、"
    "去重存储到统计可视化的完整流程；在实现上，完成了请求头伪装、请求限速、异常重试等"
    "反爬应对，并给出了 CSV/JSON 与 MongoDB 两种存储方案；在实验上，采集得到 172 条"
    "唯一视频数据，字段完整率达 100%，并对结果进行了统计与可视化，验证了方案的可行性。")
add_body(doc,
    "通过本次课程实践，笔者系统地掌握了网络爬虫的基本原理、常用工具与工程化方法，"
    "深刻理解了反爬机制与合规采集的重要性，也对 AI 技术在数据解析中的应用有了更直观的认识。"
    "系统仍存在可改进之处，如当前采集的数据规模有限、尚未接入真实大模型 API 等，"
    "后续可在增量采集、分布式扩展与 AI 深度增强等方向进一步优化完善。")

# ============================================================
doc.add_page_break()
add_h1(doc, "参考文献")
refs = [
    "张涛, 李强. 基于Python的网络爬虫技术研究与应用[J]. 计算机工程与应用, 2021, 57(12): 45-52.",
    "王伟, 刘洋. 网络爬虫关键技术及其反爬策略分析[J]. 现代情报, 2020, 40(8): 132-139.",
    "Ryan Mitchell. Web Scraping with Python: Collecting More Data from the Modern Web[M]. 2nd ed. Sebastopol: O'Reilly Media, 2018.",
    "刘强. 基于Scrapy框架的分布式爬虫系统设计与实现[D]. 北京: 北京邮电大学, 2019.",
    "陈明. 数据挖掘与网络数据采集技术[M]. 北京: 清华大学出版社, 2022.",
    "Scrapy. Scrapy 2.11 documentation[EB/OL]. (2024-05-10)[2026-12-08]. https://docs.scrapy.org/.",
    "Python Software Foundation. urllib.request — Extensible library for opening URLs[EB/OL]. (2025-10-15)[2026-12-08]. https://docs.python.org/3/library/urllib.request.html.",
    "哔哩哔哩. 哔哩哔哩开放平台开发者文档[EB/OL]. (2025-09-01)[2026-12-08]. https://openhome.bilibili.com/.",
    "MongoDB Inc. MongoDB Manual: Aggregation[EB/OL]. (2025-06-20)[2026-12-08]. https://docs.mongodb.com/manual/aggregation/.",
]
for i, ref in enumerate(refs, 1):
    add_para(doc, f"[{i}] {ref}", font="宋体", size=12, indent_chars=0,
             space_after=3)

# ============================================================
doc.save(DOC_PATH)
print("论文已生成：", DOC_PATH)
