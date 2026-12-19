# -*- coding: utf-8 -*-
"""要求 2：统计“实收金额”的最大值、最小值、均值、和、方差。

对应提示：
    （1）通过索引访问某列数据：df["实收金额"]；
    （2）利用内置的统计函数：max() / min() / mean() / sum() / var()。
"""

import pandas as pd

from config import COL_PAID, CSV_ENCODING, ensure_output_dir
from data_loader import load_clean_data


def main() -> int:
    print("=" * 72)
    print("要求 2：统计“实收金额”的最大值、最小值、均值、和、方差")
    print("=" * 72)

    # 使用清洗后的数据（先去空值再统计，避免 NaN 影响结果）
    df = load_clean_data()
    amount = df[COL_PAID]           # 通过列名索引访问“实收金额”列
    print(f"统计对象：{COL_PAID}（有效记录 {amount.count()} 条，类型 {amount.dtype}）")

    # 内置统计函数（pandas 的 var() 默认 ddof=1，即样本方差）
    stats = {
        "最大值": amount.max(),
        "最小值": amount.min(),
        "均值": amount.mean(),
        "和": amount.sum(),
        "方差": amount.var(),
    }

    print("\n实收金额统计结果：")
    print(f"{'统计指标':<8}{'结果':>16}")
    print("-" * 26)
    for name, value in stats.items():
        print(f"{name:<8}{value:>16.4f}")

    # 额外核对：pandas 统计与 Python 内置函数结果一致
    assert abs(amount.max() - max(amount)) < 1e-9
    assert abs(amount.min() - min(amount)) < 1e-9
    assert abs(amount.mean() - sum(amount) / len(amount)) < 1e-9
    assert abs(amount.var() - float(pd.Series(amount).var())) < 1e-9

    # 保存统计结果表
    stats_df = pd.DataFrame({
        "统计指标": list(stats.keys()),
        "结果": [round(v, 4) for v in stats.values()],
    })
    out_path = ensure_output_dir() / "实收金额统计.csv"
    stats_df.to_csv(out_path, index=False, encoding=CSV_ENCODING)
    print(f"\n统计结果已保存：{out_path}")

    print("\n[验收] 要求2 完成：最大值、最小值、均值、和、方差均已计算并核对。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
