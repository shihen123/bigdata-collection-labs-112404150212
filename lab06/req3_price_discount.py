# -*- coding: utf-8 -*-
"""要求 3：计算商品单价与折扣，并在数据上添加“单价”“折扣”两列。

    商品单价 = 应收金额 / 销售数量
    折扣     = 实收金额 / 应收金额

对应提示：
    （1）使用 apply() 函数代替循环；
    （2）使用 lambda 函数进行计算；
    （3）DataFrame 添加新列：df["单价"]、df["折扣"]（列标签不存在时自动新增）。
"""

import pandas as pd

from config import (
    COL_DISCOUNT,
    COL_NAME,
    COL_PAID,
    COL_QTY,
    COL_RECEIVABLE,
    COL_TIME,
    COL_UNIT_PRICE,
    CSV_ENCODING,
    ensure_output_dir,
)
from data_loader import load_clean_data


def main() -> int:
    print("=" * 72)
    print("要求 3：使用 apply() + lambda 计算“单价”和“折扣”并添加新列")
    print("=" * 72)

    df = load_clean_data()
    print(f"处理前数据形状：{df.shape[0]} 行 × {df.shape[1]} 列")
    print(f"处理前字段：{list(df.columns)}")

    # 使用 apply(axis=1) 逐行计算，替代显式 for 循环
    df[COL_UNIT_PRICE] = df.apply(
        lambda row: row[COL_RECEIVABLE] / row[COL_QTY], axis=1
    )
    df[COL_DISCOUNT] = df.apply(
        lambda row: row[COL_PAID] / row[COL_RECEIVABLE], axis=1
    )

    print(f"\n添加新列后形状：{df.shape[0]} 行 × {df.shape[1]} 列")
    print(f"添加新列后字段：{list(df.columns)}")

    # 展示关键列：前 10 条记录
    show_cols = [COL_TIME, COL_NAME, COL_QTY, COL_RECEIVABLE, COL_PAID,
                 COL_UNIT_PRICE, COL_DISCOUNT]
    print("\n前 10 条记录的单价与折扣：")
    print(df.loc[:9, show_cols].to_string(index=False))

    # 两列的基本统计，便于核对计算是否正确
    print("\n新增两列的统计摘要：")
    print(df[[COL_UNIT_PRICE, COL_DISCOUNT]].describe().round(4).to_string())

    # 逐行抽查：单价 = 应收金额/销售数量，折扣 = 实收金额/应收金额
    sample = df.loc[0]
    assert abs(sample[COL_UNIT_PRICE] - sample[COL_RECEIVABLE] / sample[COL_QTY]) < 1e-12
    assert abs(sample[COL_DISCOUNT] - sample[COL_PAID] / sample[COL_RECEIVABLE]) < 1e-12
    # 说明：原始数据中有少量记录折扣 > 1（实收金额大于应收金额），按题目要求如实保留
    over_one = int((df[COL_DISCOUNT] > 1).sum())
    print(f"\n核对：单价首行 = {sample[COL_UNIT_PRICE]:.4f}，折扣首行 = {sample[COL_DISCOUNT]:.6f}")
    print(f"说明：折扣 > 1（实收金额 > 应收金额）的记录有 {over_one} 条，按题目要求保留原值。")

    # 保存带新列的完整数据
    out_path = ensure_output_dir() / "销售明细_含单价折扣.csv"
    df.to_csv(out_path, index=False, encoding=CSV_ENCODING)
    print(f"\n添加新列后的数据已保存：{out_path}（{len(df)} 条）")

    print("\n[验收] 要求3 完成：已用 apply()+lambda 添加“单价”“折扣”两列。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
