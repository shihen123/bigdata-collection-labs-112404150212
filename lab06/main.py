# -*- coding: utf-8 -*-
"""实验6 数据处理 —— 一键运行入口（PyCharm 中右键 Run 'main' 即可）。

依次执行要求 1~4：
    1) req1_read_clean.py        读取 CSV、去空值、打印第一笔记录
    2) req2_receipt_stats.py     统计“实收金额”的 max/min/mean/sum/var
    3) req3_price_discount.py    apply()+lambda 添加“单价”“折扣”两列
    4) req4_group_sort.py        groupby()+sort_values() 统计总销量降序排名

也可以只运行指定要求：
    python main.py 1 3
"""

import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

REQUIREMENTS = {
    "1": ("req1_read_clean.py", "要求1 读取CSV、去空值并打印第一笔记录"),
    "2": ("req2_receipt_stats.py", "要求2 统计实收金额的最大/最小/均值/和/方差"),
    "3": ("req3_price_discount.py", "要求3 apply()+lambda 添加单价、折扣两列"),
    "4": ("req4_group_sort.py", "要求4 按商品名称分组统计总销量并降序排序"),
}


def run_requirement(key: str) -> int:
    script, title = REQUIREMENTS[key]
    print(f"\n{'#' * 78}\n# 运行 {title}  ->  {script}\n{'#' * 78}", flush=True)
    return subprocess.run([sys.executable, script], cwd=BASE_DIR).returncode


def main() -> int:
    keys = sys.argv[1:] or list(REQUIREMENTS.keys())
    for key in keys:
        if key not in REQUIREMENTS:
            print(f"未知要求编号：{key}，可选：{', '.join(REQUIREMENTS)}")
            return 2
    codes = [run_requirement(key) for key in keys]
    print("\n" + "=" * 78)
    print("实验6 全部要求执行完毕：" + ("全部成功" if all(c == 0 for c in codes) else "存在失败"))
    print("=" * 78)
    return 0 if all(c == 0 for c in codes) else 1


if __name__ == "__main__":
    raise SystemExit(main())
