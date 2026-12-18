# -*- coding: utf-8 -*-
"""
实验3 MySQL 数据存储1 —— PyMySQL 公共工具

封装实验要求的核心四步：连接数据库 -> 获取游标 -> 执行 SQL -> 提交事务/关闭连接，
并提供建库、建表、清空表、控制台表格打印等辅助函数。
"""

import unicodedata

import pymysql
from pymysql.cursors import DictCursor

from config import DB_CONFIG, DB_NAME


def get_connection(use_db=True, **overrides):
    """创建 PyMySQL 连接；use_db=False 时不指定数据库（用于 CREATE DATABASE）。"""
    params = dict(DB_CONFIG)
    if use_db:
        params["database"] = DB_NAME
    params.update(overrides)
    return pymysql.connect(cursorclass=DictCursor, **params)


def ensure_database():
    """创建数据库 spider（如果不存在）。"""
    conn = get_connection(use_db=False)
    try:
        with conn.cursor() as cur:
            cur.execute(
                f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` "
                "DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci"
            )
        conn.commit()
    finally:
        conn.close()
    print(f"[数据库] 已确保数据库 `{DB_NAME}` 存在（utf8mb4）")


def truncate_table(conn, table):
    """清空数据表并重置自增主键，保证脚本可重复运行且结果一致。"""
    with conn.cursor() as cur:
        cur.execute(f"TRUNCATE TABLE `{table}`")
    conn.commit()


def fetch_all(conn, sql, args=None):
    with conn.cursor() as cur:
        cur.execute(sql, args or ())
        return cur.fetchall()


# ---------------- 控制台表格打印（兼容中文宽度） ----------------
def _width(text):
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in str(text))


def _pad(text, width):
    text = str(text)
    return text + " " * max(0, width - _width(text))


def print_table(rows, columns=None, max_col_width=None, limit=None):
    """把字段字典列表打印成对齐的表格，用于控制台展示查询结果。"""
    rows = list(rows)
    if limit:
        rows = rows[:limit]
    if not rows:
        print("（无记录）")
        return
    columns = columns or list(rows[0].keys())
    data = []
    for r in rows:
        line = []
        for col in columns:
            val = "" if r.get(col) is None else str(r.get(col))
            val = " ".join(val.split())
            if max_col_width and len(val) > max_col_width:
                val = val[: max_col_width - 1] + "…"
            line.append(val)
        data.append(line)

    widths = [
        max(_width(col), *(_width(row[i]) for row in data)) for i, col in enumerate(columns)
    ]
    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    print(sep)
    print("| " + " | ".join(_pad(col, widths[i]) for i, col in enumerate(columns)) + " |")
    print(sep)
    for row in data:
        print("| " + " | ".join(_pad(val, widths[i]) for i, val in enumerate(row)) + " |")
    print(sep)
