# -*- coding: utf-8 -*-
"""要求 4：根据商品名称分组，统计各商品名称的总销量并按降序排序。

对应提示：
    （1）使用 groupby() 进行分组统计；
    （2）使用 sort_values() 进行排序。
"""

import pandas as pd

from config import COL_NAME, COL_QTY, CSV_ENCODING, ensure_output_dir
from data_loader import load_clean_data


def main() -> int:
    print("=" * 72)
    print("要求 4：按商品名称分组统计总销量并降序排序")
    print("=" * 72)

    df = load_clean_data()
    print(f"参与统计的数据：{len(df)} 条记录，{df[COL_NAME].nunique()} 种不同商品名称")

    # groupby() 分组求和，再按总销量 sort_values(ascending=False) 降序
    total_qty = (
        df.groupby(COL_NAME)[COL_QTY]
        .sum()
        .sort_values(ascending=False)
    )
    rank_df = total_qty.reset_index()
    rank_df.columns = [COL_NAME, "总销量"]
    rank_df.insert(0, "排名", range(1, len(rank_df) + 1))

    print(f"\n共统计 {len(rank_df)} 种商品，总销量合计 {rank_df['总销量'].sum():.0f}"
          f"（全量排名已保存到 output/商品总销量排名.csv）")
    print("\n各商品名称总销量降序排名：")
    print(rank_df.to_string(index=False))

    # 核对：降序、分组数量、总销量守恒
    assert rank_df["总销量"].is_monotonic_decreasing
    assert len(rank_df) == df[COL_NAME].nunique()
    assert abs(rank_df["总销量"].sum() - df[COL_QTY].sum()) < 1e-9
    print(f"\n核对：总销量前 3 名 = "
          f"{rank_df.iloc[0][COL_NAME]}({rank_df.iloc[0]['总销量']:.0f})、"
          f"{rank_df.iloc[1][COL_NAME]}({rank_df.iloc[1]['总销量']:.0f})、"
          f"{rank_df.iloc[2][COL_NAME]}({rank_df.iloc[2]['总销量']:.0f})")

    # 保存完整排名（排名、商品名称、总销量）
    out_path = ensure_output_dir() / "商品总销量排名.csv"
    rank_df.to_csv(out_path, index=False, encoding=CSV_ENCODING)
    print(f"\n商品总销量排名已保存：{out_path}（{len(rank_df)} 种商品）")

    print("\n[验收] 要求4 完成：已按商品名称分组统计总销量并降序排序。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
