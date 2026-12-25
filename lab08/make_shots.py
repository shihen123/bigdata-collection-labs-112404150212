# -*- coding: utf-8 -*-
"""把 lab08 的真实代码、控制台日志与 CSV 结果渲染成报告用截图。

用法：先运行 main.py（生成 output/ 下的日志与 CSV），再运行
    python make_shots.py
代码截图取源码（inspect.getsource），终端截图读取 output/run_*.txt，
数据表读取 output/*.csv，保证图中内容与仓库代码、实际运行结果一致。
"""

from __future__ import annotations

import csv
import inspect
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import task1_locators
import task2_extract
import task3_form_interact
import task4_dynamic_scrape
from config import OUTPUT_DIR

BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BASE_DIR / "images"
IMAGE_DIR.mkdir(exist_ok=True)

MONO = r"C:\Windows\Fonts\consola.ttf"
MONO_B = r"C:\Windows\Fonts\consolab.ttf"
CJK = r"C:\Windows\Fonts\msyh.ttc"
CJK_B = r"C:\Windows\Fonts\msyhbd.ttc"

# 深色代码编辑器配色（与 lab04 保持一致）
BG = (30, 30, 30)
BAR = (45, 45, 48)
FG = (212, 212, 212)
LINENO = (133, 133, 133)
C_KEYWORD = (86, 156, 214)
C_STRING = (206, 145, 120)
C_COMMENT = (106, 153, 85)
C_NUMBER = (181, 206, 168)
C_DEF = (220, 220, 170)
C_BUILTIN = (78, 201, 176)

KEYWORDS = {
    "import", "from", "as", "if", "else", "elif", "for", "in", "while", "def",
    "return", "try", "except", "finally", "pass", "with", "and", "or", "not",
    "None", "True", "False", "lambda", "class", "break", "continue", "raise",
}
BUILTINS = {
    "print", "len", "open", "range", "str", "int", "float", "list", "dict",
    "set", "sum", "super", "self", "isinstance", "enumerate", "zip",
}

TOKEN_RE = re.compile(
    r"(?P<comment>#.*$)"
    r"|(?P<string>(?<![\w'])(?:\"\"\"[\s\S]*?\"\"\"|f\"[^\"\n]*\"|f'[^'\n]*'|\"[^\"\n]*\"|'[^'\n]*'))"
    r"|(?P<name>[A-Za-z_]\w*)"
    r"|(?P<number>\b\d+(?:\.\d+)?\b)",
    re.M,
)


class Grid:
    """等宽排版：ASCII 字符占 1 格，中日韩字符占 2 格，保证列对齐。"""

    def __init__(self, size: int):
        self.mono = ImageFont.truetype(MONO, size)
        self.mono_b = ImageFont.truetype(MONO_B, size)
        self.cjk = ImageFont.truetype(CJK, size)
        self.cell = self.mono.getlength("M")
        self.line_h = int(size * 1.6)

    def width(self, text: str) -> float:
        return sum(2 if ord(c) > 127 else 1 for c in text) * self.cell

    def draw(self, d, x, y, text, fill):
        for ch in text:
            if ord(ch) > 127:
                d.text((x, y), ch, font=self.cjk, fill=fill)
                x += 2 * self.cell
            else:
                d.text((x, y), ch, font=self.mono, fill=fill)
                x += self.cell


def tokenize(line: str):
    """把一行代码切成 [(片段, 颜色), ...]，用于语法上色。"""
    out, pos = [], 0
    for m in TOKEN_RE.finditer(line):
        if m.start() > pos:
            out.append((line[pos:m.start()], FG))
        text = m.group(0)
        if m.lastgroup == "comment":
            out.append((text, C_COMMENT))
        elif m.lastgroup == "string":
            out.append((text, C_STRING))
        elif m.lastgroup == "number":
            out.append((text, C_NUMBER))
        else:
            if text in KEYWORDS:
                out.append((text, C_KEYWORD))
            elif text in BUILTINS:
                out.append((text, C_BUILTIN))
            elif line[: m.start()].rstrip().endswith("def"):
                out.append((text, C_DEF))
            else:
                out.append((text, FG))
        pos = m.end()
    if pos < len(line):
        out.append((line[pos:], FG))
    return out


def render_code(sections, filename: str, size: int = 14, pad: int = 26):
    """sections = [(标题, [代码行]), ...]，渲染成带标题栏的深色代码图。"""
    grid = Grid(size)
    bar_h, gap = 42, 14
    max_cells = 0
    for _, lines in sections:
        for ln in lines:
            max_cells = max(max_cells, sum(2 if ord(c) > 127 else 1 for c in ln))
    code_w = int(max_cells * grid.cell) + pad * 2 + int(4.2 * grid.cell)
    total_h = pad
    for _, lines in sections:
        total_h += bar_h + len(lines) * grid.line_h + gap
    total_h += pad

    img = Image.new("RGB", (code_w, total_h), BG)
    d = ImageDraw.Draw(img)
    f_bar = ImageFont.truetype(CJK_B, 14)

    y = pad
    for title, lines in sections:
        d.rectangle([0, y, code_w, y + bar_h], fill=BAR)
        d.text((pad, y + 11), title, font=f_bar, fill=(215, 215, 215))
        y += bar_h
        for i, line in enumerate(lines, 1):
            d.text((pad, y), f"{i:>3}", font=grid.mono, fill=LINENO)
            x = pad + 4.2 * grid.cell
            for text, color in tokenize(line):
                grid.draw(d, x, y, text, color)
                x += grid.width(text)
            y += grid.line_h
        y += gap

    path = IMAGE_DIR / filename
    img.save(path)
    print(f"  {filename}  {img.width}x{img.height}")
    return path


def line_color(line: str):
    """终端行着色：成功/True 绿色，失败/False 红色，任务标题蓝色。"""
    if line.startswith("=") or line.startswith("#"):
        return (120, 130, 140)
    if any(k in line for k in ("True", "成功", "一致", "已保存", "就绪", "正常", "通过")):
        return (126, 211, 133)
    if "False" in line or "失败" in line or "无法" in line:
        return (255, 123, 114)
    if line.startswith("任务") or line.startswith("["):
        return (121, 192, 255)
    return (220, 220, 220)


def render_terminal(log_name: str, filename: str, title: str,
                    start_marker: str | None = None, end_marker: str | None = None):
    """读取真实运行日志，渲染成终端窗口样式截图。"""
    lines = (OUTPUT_DIR / log_name).read_text(encoding="utf-8").splitlines()
    if start_marker:
        for idx, line in enumerate(lines):
            if start_marker in line:
                lines = lines[idx:]
                break
    if end_marker:
        for idx, line in enumerate(lines):
            if end_marker in line:
                lines = lines[:idx]
                break
    while lines and not lines[-1].strip():
        lines.pop()

    size, pad, bar_h = 14, 20, 38
    grid = Grid(size)
    max_cells = max((sum(2 if ord(c) > 127 else 1 for c in ln) for ln in lines), default=40)
    width = max(760, int(max_cells * grid.cell) + pad * 2 + 8)
    height = bar_h + pad * 2 + len(lines) * grid.line_h
    img = Image.new("RGB", (width, height), (12, 12, 12))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, width, bar_h], fill=(38, 38, 38))
    for i, color in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([14 + i * 18, 14, 24 + i * 18, 24], fill=color)
    d.text((78, 10), title, font=ImageFont.truetype(CJK_B, 14), fill=(220, 220, 220))
    y = bar_h + pad
    for line in lines:
        grid.draw(d, pad, y, line, line_color(line))
        y += grid.line_h

    path = IMAGE_DIR / filename
    img.save(path)
    print(f"  {filename}  {img.width}x{img.height}")
    return path


def render_table(blocks, filename: str, size: int = 14, footer: str | None = None):
    """blocks = [(标题, 表头, 数据行), ...]，渲染成浅色数据表图。"""
    f = ImageFont.truetype(CJK, size)
    fb = ImageFont.truetype(CJK_B, size)
    f_title = ImageFont.truetype(CJK_B, 15)
    f_foot = ImageFont.truetype(CJK, 12)
    row_h, pad, bar_h = int(size * 2.1), 18, 38

    block_widths = []
    for _, header, rows in blocks:
        widths = []
        for r in [header] + rows:
            for i, cell in enumerate(r):
                w = f.getlength(cell) + 28
                if len(widths) <= i:
                    widths.append(w)
                else:
                    widths[i] = max(widths[i], w)
        block_widths.append(widths)

    canvas_w = int(max(max(sum(w) for w in block_widths),
                       f_foot.getlength(footer) if footer else 0)) + pad * 2
    total_h = pad
    for _, header, rows in blocks:
        total_h += bar_h + row_h * (len(rows) + 1) + pad
    if footer:
        total_h += 26
    total_h += pad
    img = Image.new("RGB", (canvas_w, total_h), (255, 255, 255))
    d = ImageDraw.Draw(img)

    y = pad
    for (title, header, rows), widths in zip(blocks, block_widths):
        table_w = int(sum(widths))
        d.text((pad, y), title, font=f_title, fill=(31, 35, 40))
        y += bar_h
        for ri, row in enumerate([header] + rows):
            fill = (243, 244, 246) if ri == 0 else ((255, 255, 255) if ri % 2 else (250, 251, 252))
            d.rectangle([pad, y, pad + table_w, y + row_h], fill=fill)
            x = pad
            for ci, cell in enumerate(row):
                font = fb if ri == 0 else f
                d.text((x + 12, y + (row_h - size) // 2 - 2), cell, font=font, fill=(31, 35, 40))
                x += widths[ci]
            d.line([pad, y, pad + table_w, y], fill=(208, 215, 222))
            y += row_h
        d.line([pad, y, pad + table_w, y], fill=(208, 215, 222))
        x = pad
        for w in widths:
            d.line([x, y - row_h * (len(rows) + 1), x, y], fill=(208, 215, 222))
            x += w
        d.line([pad + table_w, y - row_h * (len(rows) + 1), pad + table_w, y], fill=(208, 215, 222))
        y += pad
    if footer:
        d.text((pad + 2, y + 2), footer, font=f_foot, fill=(92, 105, 122))

    path = IMAGE_DIR / filename
    img.save(path)
    print(f"  {filename}  {img.width}x{img.height}")
    return path


def read_csv(name: str):
    with open(OUTPUT_DIR / name, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    return rows[0], rows[1:]


def fmt_size(n: int) -> str:
    if n < 1024:
        return f"{n} B"
    if n < 1024 * 1024:
        return f"{n / 1024:.1f} KB"
    return f"{n / 1024 / 1024:.2f} MB"


def make_code_shots() -> None:
    print("生成代码截图：")
    render_code(
        [("lab08/task1_locators.py   run()  四种 Locator 定位方式",
          inspect.getsource(task1_locators.run).rstrip().split("\n"))],
        "01_task1_code.png", size=13,
    )
    render_code(
        [("lab08/task2_extract.py   run()  文本 / 属性 / 批量内容提取",
          inspect.getsource(task2_extract.run).rstrip().split("\n"))],
        "04_task2_code.png", size=13,
    )
    render_code(
        [("lab08/task3_form_interact.py   run()  表单输入 / 下拉 / 勾选 / 悬停 / 提交",
          inspect.getsource(task3_form_interact.run).rstrip().split("\n"))],
        "08_task3_code.png", size=13,
    )
    render_code(
        [
            ("lab08/task4_dynamic_scrape.py   parse_card()  解析一张电影卡片",
             inspect.getsource(task4_dynamic_scrape.parse_card).rstrip().split("\n")),
            ("lab08/task4_dynamic_scrape.py   crawl_pages()  点击翻页 + 去重 + 等待首条变化",
             inspect.getsource(task4_dynamic_scrape.crawl_pages).rstrip().split("\n")),
        ],
        "12_task4_movies_code.png", size=12,
    )


def make_terminal_shots() -> None:
    print("生成运行结果截图：")
    render_terminal("run_task1.txt", "02_task1_result.png",
                    "Python 3.10.8  —  任务1 Locator 定位器专项练习")
    render_terminal("run_task2.txt", "05_task2_result.png",
                    "Python 3.10.8  —  任务2 内容提取专项练习")
    render_terminal("run_task3.txt", "09_task3_result.png",
                    "Python 3.10.8  —  任务3 页面交互操作练习")
    render_terminal("run_task4.txt", "10_task4_scroll_result.png",
                    "Python 3.10.8  —  任务4（1）百度图片滚动加载",
                    end_marker="【4.2")
    render_terminal("run_task4.txt", "13_task4_movies_result.png",
                    "Python 3.10.8  —  任务4（2）电影列表站翻页爬取与 CSV 保存",
                    start_marker="【4.2")
    render_terminal("run_summary.txt", "17_main_all.png",
                    "Python 3.10.8  —  main.py 一键运行汇总")


def make_table_shots() -> None:
    print("生成数据表截图：")
    header, rows = read_csv("movies.csv")
    idx = {name: i for i, name in enumerate(header)}
    preview = [
        [r[idx["序号"]], r[idx["书名"]], r[idx["类型"]], r[idx["地区"]],
         r[idx["上映时间"]], r[idx["时长"]], r[idx["评分"]]]
        for r in rows[:10]
    ]
    render_table(
        [("ssr1.scrape.center 电影列表采集结果（前 10 条 / 共 100 条）",
          ["序号", "书名", "类型", "地区", "上映时间", "时长", "评分"], preview)],
        "14_movies_table.png", size=12,
        footer="数据来源：lab08/output/movies.csv（10 页 × 10 条 = 100 条，去重后 0 重复）",
    )

    print("生成输出文件清单：")
    specs = [
        ("movies.csv", "电影列表站 100 条（9 列，含类型/地区/时长/评分/链接）"),
        ("task4_movies_pages.csv", "逐页卡片数、新增条数与累计条数"),
        ("task4_scroll.csv", "百度图片滚动前与 3 次滚动后的有效大图数量"),
        ("task1_locators.csv", "四种定位方式与 count() 命中数量"),
        ("task2_extract.csv", "文本 / 属性 / 批量提取结果"),
        ("task2_nav_links.csv", "百度首页左上角 21 个导航文本"),
        ("task2_hrefs.csv", "百度首页 69 个带 href 的链接"),
        ("task3_form.csv", "表单交互各步骤读取值"),
        ("run_summary.txt", "main.py 一键运行汇总"),
        ("run_all.txt", "全部任务完整控制台日志"),
    ]
    rows = []
    for name, desc in specs:
        p = OUTPUT_DIR / name
        if p.suffix == ".csv":
            with open(p, newline="", encoding="utf-8-sig") as f:
                data = list(csv.reader(f))
            rows.append([name, str(len(data) - 1), str(len(data[0])), fmt_size(p.stat().st_size), desc])
        else:
            rows.append([name, "—", "—", fmt_size(p.stat().st_size), desc])
    render_table(
        [("lab08/output  结果文件清单", ["文件名", "数据行数", "列数", "大小", "内容说明"], rows)],
        "16_output_files.png", size=12,
        footer="另有各任务单独日志 run_task1.txt ~ run_task4.txt 保存在 output/；5 张真实浏览器截图在 images/。",
    )


def main() -> None:
    make_code_shots()
    make_terminal_shots()
    make_table_shots()
    print("完成")


if __name__ == "__main__":
    main()
