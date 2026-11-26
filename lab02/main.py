# -*- coding: utf-8 -*-
"""实验2 网页解析 —— 一键运行入口

在 PyCharm 中直接右键运行本文件，即可依次执行两个案例：

    案例1  中国大学排名爬取存储  -> output/school.csv
    案例2  百度新闻爬取          -> output/baidunews.csv
"""

from __future__ import annotations

import case1_university_rank
import case2_baidu_news


def main():
    print("=" * 60)
    print("案例1  中国大学排名爬取存储")
    print("=" * 60)
    case1_university_rank.main()

    print()
    print("=" * 60)
    print("案例2  百度新闻爬取")
    print("=" * 60)
    case2_baidu_news.main()

    print()
    print("全部案例执行完毕，结果文件位于 output/ 目录。")


if __name__ == "__main__":
    main()
