# -*- coding: utf-8 -*-
"""把 lab07 的真实代码、控制台日志与 CSV 结果渲染成报告用截图。

用法：先运行 main.py（生成 output/ 下的日志与 CSV），再运行
    python make_shots.py

生成到 images/（真实浏览器截图由各任务脚本直接写入 images/）：
    01_task1_version.png                 任务1 版本与内核校验（终端）
    02_task2_code.png                    任务2 核心代码
    03_task2_result.png                  任务2 运行输出（终端）
    05_task3_compare.png                 任务3 无头/有头对比输出（终端）
    06_task4_code.png                    任务4 核心代码
    07_task4_result.png                  任务4 运行输出（终端）
    10_task5_code.png                    任务5 核心代码
    11_task5_result.png                  任务5 运行输出（终端）
    12_task6_code.png                    任务6 核心代码
    13_task6_result.png                  任务6 运行输出（终端，2026 部分）
    14_shanghairanking_2026_top10.png    2026 主榜前 10 名数据表
    15_shanghairanking_2020_2026_top3.png 2020—2026 各年前三名对比表
    17_output_files.png                  output/ 结果文件清单
    18_main_all.png                      main.py 一键运行汇总

说明：代码截图直接取源码（inspect.getsource），终端截图直接读取 output/run_*.txt，
数据表直接读取 output/*.csv，保证图中内容与仓库代码、实际运行结果一致。
"""

from __future__ import annotations

import csv
import inspect
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import task2_visit_page
import task4_screenshot_info
import task5_context_isolation
import task6_shanghairanking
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


def render_terminal(log_name: str, filename: str, title: str, start_marker: str | None = None):
    """读取真实运行日志，渲染成终端窗口样式截图。"""
    lines = (OUTPUT_DIR / log_name).read_text(encoding="utf-8").splitlines()
    if start_marker:
        for idx, line in enumerate(lines):
            if start_marker in line:
                lines = lines[idx:]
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
        [("lab07/task2_visit_page.py   run()  启动有头浏览器并访问百度",
          inspect.getsource(task2_visit_page.run).rstrip().split("\n"))],
        "02_task2_code.png",
    )
    render_code(
        [("lab07/task4_screenshot_info.py   run()  整页截图、页面信息与元素截图",
          inspect.getsource(task4_screenshot_info.run).rstrip().split("\n"))],
        "06_task4_code.png",
    )
    render_code(
        [("lab07/task5_context_isolation.py   check_contexts()  对比两个上下文的 Cookie",
          inspect.getsource(task5_context_isolation.check_contexts).rstrip().split("\n"))],
        "10_task5_code.png",
    )
    render_code(
        [
            ("lab07/task6_shanghairanking.py   parse_school()  拆分学校名称与标签",
             inspect.getsource(task6_shanghairanking.parse_school).rstrip().split("\n")),
            ("lab07/task6_shanghairanking.py   collect_year()  等待表格渲染并解析每一行",
             inspect.getsource(task6_shanghairanking.collect_year).rstrip().split("\n")),
        ],
        "12_task6_code.png",
    )


def make_terminal_shots() -> None:
    print("生成运行结果截图：")
    render_terminal("run_task1.txt", "01_task1_version.png",
                    "Python 3.10.8  —  任务1 版本与内核校验")
    render_terminal("run_task2.txt", "03_task2_result.png",
                    "Python 3.10.8  —  任务2 启动浏览器并访问页面")
    render_terminal("run_task3.txt", "05_task3_compare.png",
                    "Python 3.10.8  —  任务3 无头模式与有头模式对比")
    render_terminal("run_task4.txt", "07_task4_result.png",
                    "Python 3.10.8  —  任务4 页面截图与页面信息获取")
    render_terminal("run_task5.txt", "11_task5_result.png",
                    "Python 3.10.8  —  任务5 浏览器上下文隔离验证")
    render_terminal("run_task6.txt", "13_task6_result.png",
                    "Python 3.10.8  —  任务6 软科中国大学排名采集（2026 部分）",
                    start_marker="2026 年页面截图已保存")
    render_terminal("run_summary.txt", "18_main_all.png",
                    "Python 3.10.8  —  main.py 一键运行汇总")


def make_table_shots() -> None:
    print("生成数据表截图：")
    header, rows = read_csv("shanghairanking_2026_top10.csv")
    idx = {name: i for i, name in enumerate(header)}
    top10_rows = [
        [r[idx["rank"]], r[idx["school_cn"]], r[idx["region"]],
         r[idx["type"]], r[idx["score"]], r[idx["level_score"]]]
        for r in rows
    ]
    render_table(
        [("2026 软科中国大学排名（主榜）前 10 名", ["排名", "学校名称", "地区", "类型", "总分", "办学层次"], top10_rows)],
        "14_shanghairanking_2026_top10.png",
        footer="数据来源：https://www.shanghairanking.cn/rankings/bcur/2026 ，output/shanghairanking_2026_top10.csv（10 条）",
    )

    header, rows = read_csv("shanghairanking_2020_2026_top10.csv")
    idx = {name: i for i, name in enumerate(header)}
    years = sorted({r[idx["year"]] for r in rows})
    trend_rows = []
    for year in years:
        top3 = [r for r in rows if r[idx["year"]] == year][:3]
        trend_rows.append([year] + [f"{r[idx['school_cn']]}  {r[idx['score']]}" for r in top3])
    render_table(
        [("2020—2026 软科中国大学排名（主榜）前三名", ["年度", "第 1 名", "第 2 名", "第 3 名"], trend_rows)],
        "15_shanghairanking_2020_2026_top3.png",
        footer="数据来源：output/shanghairanking_2020_2026_top10.csv（7 个年度 × 前 10 名 = 70 条，此处展示各年前 3 名）",
    )

    print("生成输出文件清单：")
    specs = [
        ("shanghairanking_2026_top10.csv", "2026 主榜前 10 名（结构化字段）"),
        ("shanghairanking_2026_all.csv", "2026 主榜首页 30 条"),
        ("shanghairanking_2020_2026_top10.csv", "2020—2026 各年前 10 名（70 条）"),
        ("task3_compare.csv", "无头/有头模式耗时与页面信息对比"),
        ("task5_cookies.csv", "两个上下文的 Cookie 检查结果"),
        ("task4_page_info.txt", "任务4 页面信息与截图尺寸"),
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
        [("lab07/output  结果文件清单", ["文件名", "数据行数", "列数", "大小", "内容说明"], rows)],
        "17_output_files.png",
        footer="另有各任务单独日志 run_task1.txt ~ run_task6.txt 保存在 output/；浏览器截图在 images/。",
    )


def main() -> None:
    make_code_shots()
    make_terminal_shots()
    make_table_shots()
    print("完成")


if __name__ == "__main__":
    main()
