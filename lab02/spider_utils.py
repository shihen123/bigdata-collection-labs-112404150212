# -*- coding: utf-8 -*-
"""实验2 网页解析 —— 通用爬虫工具函数

爬虫程序的三个步骤中，「网页数据获取」和「数据存储」两个步骤在
不同的爬取任务里几乎完全一样，因此抽成通用函数：
    get_html(url)            发送 GET 请求，返回网页 HTML 源码
    save_csv(rows, path)     把二维列表写入 CSV 文件

这样每个案例只需要关注自己的解析函数 parser()，
两个案例的代码结构与教材 4.2.3 节给出的通用函数保持一致。
"""

from __future__ import annotations

import csv
import os
import sys

import requests

# 目标站点是教学演示站，个别时段响应较慢，超时时间给宽一些
DEFAULT_TIMEOUT = 20

# 教材为了简化代码去掉了 User-Agent；实际运行带上更接近浏览器，
# 可减少被服务端拒绝的概率
DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
}


def get_html(url, timeout=DEFAULT_TIMEOUT, headers=None, retries=3):
    """GET 请求通用函数：返回网页文本，请求失败时返回 None。

    参数
        url      目标网页地址
        timeout  单次请求超时时间（秒）
        headers  请求头，默认使用浏览器 UA
        retries  失败重试次数，教学站点偶发超时，重试可提高成功率

    异常处理
        把网络访问异常（连接超时、DNS 解析失败、4xx/5xx 状态码等）
        统一捕获并打印，不让程序直接崩溃，这是实验要求(1)的内容。
    """
    for attempt in range(1, retries + 1):
        try:
            r = requests.get(url, timeout=timeout, headers=headers or DEFAULT_HEADERS)
            r.encoding = r.apparent_encoding   # 用返回内容推断编码，避免中文乱码
            r.raise_for_status()               # 状态码不是 200 时抛出 HTTPError
            return r.text                      # 返回网页的文本内容
        except requests.exceptions.RequestException as error:
            print(f"[请求失败 {attempt}/{retries}] {url} -> {error}", file=sys.stderr)
    return None


def save_csv(rows, path, header=None):
    """把二维列表 rows 写入 CSV 文件。

    说明
        1. 编码使用 utf-8-sig：带 BOM 的 UTF-8，Windows 下用 Excel
           直接双击打开也不会出现中文乱码。
        2. open() 必须写 newline=""，否则 Windows 平台会把 "\\n"
           再转成 "\\r\\n"，CSV 里会多出空行。
        3. 使用 "w" 模式（教材示例为 "a+"）：每次运行重新生成结果文件，
           避免重复运行造成数据重复追加。
    """
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)      # 保证 output/ 目录存在
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        if header:
            writer.writerow(header)            # 表头
        writer.writerows(rows)                 # 一次性写入多行
    print(f"已写入 {len(rows)} 条记录 -> {path}")
