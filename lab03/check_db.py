# -*- coding: utf-8 -*-
"""实验3 数据库状态检查：确认 MySQL 服务、PyMySQL 连接、spider 库及数据表记录数。"""

import os
import sys
from importlib.metadata import version

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import DB_CONFIG, DB_NAME  # noqa: E402
from db_utils import fetch_all, get_connection  # noqa: E402


def main():
    print("PyMySQL 版本：", version("pymysql"))
    print(f"连接目标：{DB_CONFIG['user']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}  数据库：{DB_NAME}")
    try:
        conn = get_connection(use_db=False)
    except Exception as e:  # noqa: BLE001
        print("[失败] 无法连接 MySQL：", e)
        print("请确认 MySQL 服务已启动、账号密码正确（可用环境变量 LAB3_DB_PASSWORD 覆盖）")
        return 1

    try:
        info = fetch_all(conn, "SELECT VERSION() AS version, USER() AS user, @@port AS port")[0]
        print(f"[成功] MySQL 服务版本：{info['version']}，当前用户：{info['user']}，端口：{info['port']}")
        dbs = [list(r.values())[0] for r in fetch_all(conn, "SHOW DATABASES")]
        print("已有数据库：", "、".join(dbs))
    finally:
        conn.close()

    if DB_NAME not in dbs:
        print(f"数据库 `{DB_NAME}` 尚未创建，请先运行 python demo_7_2_info.py")
        return 0

    conn = get_connection()
    try:
        names = [list(r.values())[0] for r in fetch_all(conn, "SHOW TABLES")]
        print(f"\n`{DB_NAME}` 库中的数据表：")
        for name in names:
            n = fetch_all(conn, f"SELECT COUNT(*) AS n FROM `{name}`")[0]["n"]
            print(f"  - {name}：{n} 条记录")
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
