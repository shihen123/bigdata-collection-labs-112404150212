# -*- coding: utf-8 -*-
"""
实验3 要求（2）—— 参考教材 7.2：创建数据库 spider、创建表 info，
并使用 Python（PyMySQL）连接数据库后向 info 表新增数据。

运行：python demo_7_2_info.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from db_utils import ensure_database, fetch_all, get_connection, print_table, truncate_table

TABLE_DDL = """
CREATE TABLE IF NOT EXISTS info (
    id   INT AUTO_INCREMENT PRIMARY KEY COMMENT '编号（自增主键）',
    name VARCHAR(50) NOT NULL COMMENT '姓名',
    age  INT NOT NULL COMMENT '年龄'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='教材7.2 PyMySQL 新增数据演示表'
"""

SAMPLE_ROWS = [("张三", 20), ("李四", 22), ("王五", 19), ("赵六", 21)]


def main():
    # 第 1 步：创建数据库 spider（如果不存在）
    ensure_database()

    # 第 2 步：连接 spider 库，创建表 info
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(TABLE_DDL)
            truncate_table(conn, "info")   # 便于重复运行演示，先清空旧数据
            print("[建表] CREATE TABLE IF NOT EXISTS info (id, name, age) —— 完成")

            # 第 3 步：使用 Python 连接数据库后，向 info 表新增数据（参数化 SQL）
            cur.executemany("INSERT INTO info (name, age) VALUES (%s, %s)", SAMPLE_ROWS)
            conn.commit()
            print(f"[新增] 使用 cursor.executemany() 向 info 表新增 {cur.rowcount} 条数据并 commit()：")
            for name, age in SAMPLE_ROWS:
                print(f"        INSERT INTO info(name, age) VALUES ('{name}', {age})")

            # 第 4 步：查询验证新增结果
            rows = fetch_all(conn, "SELECT id, name, age FROM info ORDER BY id")
            print(f"\n[查询] SELECT id, name, age FROM info ORDER BY id —— 共 {len(rows)} 条：")
            print_table(rows, ["id", "name", "age"])
    finally:
        conn.close()   # 关闭连接，释放资源


if __name__ == "__main__":
    main()
