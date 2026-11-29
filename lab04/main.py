# -*- coding: utf-8 -*-
"""实验4 动态网页爬取 —— 一键运行入口

在 PyCharm 中右键运行本文件，依次执行两个案例：

    案例1  百度检索自动化      -> output/baidu_results.csv        images/02_baidu_result.png
    案例2  软科排名翻页爬取    -> output/shanghairanking.csv      images/03_rank_page1.png 等
"""

from __future__ import annotations

import case1_baidu_search
import case2_shanghairanking


def main():
    case1_baidu_search.main()
    print()
    case2_shanghairanking.main()
    print()
    print("全部案例执行完毕，结果在 output/ 目录，截图在 images/ 目录。")


if __name__ == "__main__":
    main()
