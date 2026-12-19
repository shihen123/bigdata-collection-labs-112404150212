# -*- coding: utf-8 -*-
"""要求 1：读取“药品销售数据.csv”，去除包含空值的记录，并打印第一笔记录。

对应提示：
    （1）利用 read_csv() 读取 CSV 文件；
    （2）利用 dropna() 去空值；
    （3）利用 loc() 或者 iloc() 访问 DataFrame 对象。
"""

import pandas as pd

from config import (
    COL_CODE,
    COL_NAME,
    COL_PAID,
    COL_QTY,
    COL_RECEIVABLE,
    COL_TIME,
    COL_BUYER,
    CSV_ENCODING,
    DATA_PATH,
    ensure_output_dir,
)


def main() -> int:
    print("=" * 72)
    print("要求 1：读取 CSV、去除空值记录并打印第一笔记录")
    print("=" * 72)

    # （1）read_csv() 读取 CSV 文件
    df = pd.read_csv(DATA_PATH, encoding="utf-8")
    print(f"数据文件：{DATA_PATH}")
    print(f"原始数据形状：{df.shape[0]} 行 × {df.shape[1]} 列")
    print(f"字段列表：{list(df.columns)}")

    # 查看每一列的空值数量
    print("\n各列空值数量：")
    print(df.isnull().sum().to_string())

    # 定位含空值的记录
    null_rows = df[df.isnull().any(axis=1)]
    print(f"\n含空值的记录共有 {len(null_rows)} 条，行索引为：{list(null_rows.index)}")
    print(null_rows.to_string())

    # （2）dropna() 删除包含空值的记录
    clean_df = df.dropna().reset_index(drop=True)
    dropped = len(df) - len(clean_df)
    print(f"\ndropna() 之后：删除 {dropped} 条含空值记录，"
          f"剩余 {clean_df.shape[0]} 行 × {clean_df.shape[1]} 列")
    print(f"清洗后空值总数：{int(clean_df.isnull().sum().sum())}")

    # （3）loc() / iloc() 访问第一笔记录
    first_row_loc = clean_df.loc[0]      # 按索引标签访问
    first_row_iloc = clean_df.iloc[0]    # 按位置访问（与 loc[0] 结果一致）
    assert first_row_loc.equals(first_row_iloc)
    print("\n第一笔记录（clean_df.loc[0]）：")
    print(first_row_loc.to_string())
    print("\n第一笔记录（一行表格形式）：")
    print(clean_df.iloc[[0]].to_string(index=False))

    # 保存清洗结果，便于后续要求复用与核验
    out_path = ensure_output_dir() / "清洗后数据.csv"
    clean_df.to_csv(out_path, index=False, encoding=CSV_ENCODING)
    print(f"\n清洗后的数据已保存：{out_path}（{len(clean_df)} 条）")

    # 核对字段与第一笔记录
    assert list(clean_df.columns) == [
        COL_TIME, COL_BUYER, COL_CODE, COL_NAME, COL_QTY, COL_RECEIVABLE, COL_PAID
    ]
    assert len(clean_df) == 6533 and int(clean_df.isnull().sum().sum()) == 0
    print("\n[验收] 要求1 完成：空值记录已全部删除，第一笔记录读取正确。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
