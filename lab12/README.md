# 实验12 Playwright 综合实践四：分页、滚动加载与 Cookie 持久化实战

- 姓名：洪英杰
- 学号：112404150212
- 班级：软件工程1242班
- 课程：大数据采集与处理
- 指导教师：李芬芬
- 实验内容：分页翻页爬取（点击 Next 与 URL 规律两种方式）、无限滚动加载爬取（高度判据 + 去重）、登录操作与 Cookie 保存/复用（storage_state）及无 Cookie 对照、综合项目——带登录态分页采集教学平台新书列表 55 页 547 条保存 CSV

## 一、实验目标

1. 掌握 Playwright 实现分页翻页爬取的两种方式：点击“下一页”按钮（`li.next a`）与按 URL 规律（`/page/N/`）直接访问，并正确设置翻页终止条件；
2. 掌握无限滚动加载爬取：`window.scrollTo(0, document.body.scrollHeight)` 触发懒加载，以 `scrollHeight` 连续两轮不变作为到底判据，并用集合对滚动重复数据去重；
3. 掌握登录操作与 Cookie 持久化：表单登录、`page.expect_navigation()` 捕获整页跳转、`context.storage_state(path=...)` 保存登录态、`browser.new_context(storage_state=...)` 复用登录态实现免登录，并用无 Cookie 对照验证；
4. 能够综合运用 Playwright 各项技术（stealth 隐身、登录态复用、分页爬取、结构化字段提取、随机延时、CSV 保存）完成完整采集项目，并理解登录态文件属于敏感凭据、不得提交到代码仓库。

## 二、实验环境

| 项目 | 内容 |
| --- | --- |
| 操作系统 | Windows 11 |
| 开发语言 | Python 3.10.8（`C:\Users\shihen\AppData\Local\Programs\Python\Python310\python.exe`） |
| 依赖包 | playwright 1.66.1、playwright-stealth 2.0.3（任务四隐身）、random / csv（标准库）、Pillow 12.2.0；`requirements.txt`：playwright>=1.66.0、playwright-stealth>=2.0.3、Pillow>=10.0.0 |
| 浏览器内核 | Chromium 161.0.8219.4，安装目录 `D:\ms-playwright` |
| 编辑器 | PyCharm 2026.2.3（`lab12/` 工程）+ 命令行 C 盘 Python 3.10.8 |
| 测试站点 | `https://quotes.toscrape.com/`（静态分页，10 页 100 条）、`https://quotes.toscrape.com/scroll`（无限滚动）、教学平台 `http://47.94.134.73`（登录后新书列表） |
| 输出位置 | `lab12/output/`（10 个 CSV、登录态文件 `login_state.json` 与运行日志）、`lab12/images/`（16 张截图） |

> 说明：`output/login_state.json` 是登录后保存的 session Cookie，属于敏感凭据，已写入 `.gitignore` 不随仓库提交；脚本日志只打印 Cookie 名称与域名，不打印 Cookie 值。演示账号可通过环境变量 `LAB12_USER` / `LAB12_PASS` 覆盖。

## 三、实验步骤

| 步骤 | 内容 | 产出 |
| --- | --- | --- |
| 1 | 阅读实践12 指导书，确认 4 个任务要求，探测 quotes 分页/滚动页与教学平台登录流程 | 任务清单与探测记录 |
| 2 | 在 `lab12/` 下搭建工程：`config.py` 集中管理站点地址、视口、超时、演示账号与 `STATE_FILE` 路径；`browser_utils.py` 封装日志落盘、浏览器/上下文与 `save_csv()`；4 个任务脚本 + `main.py` + `make_shots.py` | 项目骨架 |
| 3 | 任务1：方式一点击 `li.next a` 翻页（`count()==0` 终止），方式二按 `/page/N/` 遍历 1~10 页，比较两种方式结果集合 | `output/quotes_next.csv`、`task1_compare.csv`、截图 01~03 |
| 4 | 任务2：无限滚动，连续两轮 `scrollHeight` 不变退出，每轮记录高度与新增条数 | `output/quotes_scroll.csv`、`task2_scroll_rounds.csv`、截图 04~06 |
| 5 | 任务3：有头模式表单登录 → 保存 `login_state.json` → 新上下文加载 state 验证免登录 → 无 Cookie 对照被重定向 `/login` | `output/task3_compare.csv`、截图 07~10 |
| 6 | 任务4：Stealth + `storage_state` 复用登录态 + 动态读取分页栏总页数 + 13 列字段解析 + 随机延时，采集新书列表 | `output/books.csv`、`task4_pages.csv`、截图 11~14 |
| 7 | `main.py` 一键运行 4 个任务，`make_shots.py` 由真实源码/日志/CSV 渲染截图 | `output/run_all.txt`、截图 15~16 |
| 8 | 整理 README / REPORT 与 Word 报告，检查 git 状态（确认 `login_state.json` 未入库）并提交推送 | 报告文档 + Git 提交 |

## 四、验收标准与结果

| 任务 | 应达到的结果 | 实际结果 |
| --- | --- | --- |
| 1 分页翻页 | 两种翻页方式均正确翻页并终止 | 点击 Next：10 页 × 10 条 = 100 条，第 10 页后 `li.next a` 数量为 0 终止；URL 规律 `/page/1/`~`/page/10/`：10 页 100 条；两种方式去重后均 100 条，结果集合**一致（True）** |
| 2 无限滚动 | 滚动加载全部条目并正确停止、去重 | 滚动 **11 轮**，最终高度 **15911 px**，连续两轮高度不变判定到底；去重后采集 **100 条**、0 重复 |
| 3 登录与 Cookie | 保存登录态、复用免登录、无 Cookie 被拦截 | 阶段一登录保存成功（页面出现「退出登录」）；阶段二加载 state 直接进入首页，`http://47.94.134.73/`，显示「欢迎用户：abc01」；阶段三空白上下文访问首页被重定向到 `/login` |
| 4 综合项目 | 登录态分页采集新书列表，保存 CSV | 分页栏动态读取总页数 **55**；逐页采集 55 页（第 1~54 页各 10 条、第 55 页 7 条），共 **547 条 × 13 列**保存 `books.csv`；按（书名, 豆瓣链接）去重仍 547 条 |

## 五、结果摘要

### 1. 新书列表数据概况（`output/books.csv`）

| 指标 | 数值 |
| --- | --- |
| 总页数（分页栏 `.pagination a.page-link` 最大值） | 55 |
| 记录数 | 547 条（54×10 + 7） |
| 列数 | 13 列：序号、书名、国籍、作者、出版年月、出版社、价格、装帧、评分、评价人数、豆瓣链接、入库时间、来源页码 |
| 去重结果 | 按（书名, 豆瓣链接）去重后仍 547 条 |
| 不同豆瓣链接 | 543 个 |
| 出版社数量 | 94 个 |
| 源数据缺失 | 评分缺失 282 条、出版年月缺失 227 条、价格缺失 46 条（如实保留为空） |

**前 5 条示例**：

| 序号 | 书名 | 作者 | 出版社 | 价格 | 评分 | 来源页码 |
| ---: | --- | --- | --- | --- | ---: | ---: |
| 1 | 斩杀线：美国中产一夜返贫的真相 | 布莱恩·巴斯 | 浙江人民出版社 | 78.00元 | — | 1 |
| 2 | 未失之物的经济学 | 安妮·卡森 | 四川人民出版社 | 58.00 | 9.1 | 1 |
| 3 | 某种物质的爱 | 千先兰 | 广西师范大学出版社 | 58 | 8.2 | 1 |
| 4 | 后人类女性主义 | 罗西·布拉伊多蒂 | 上海社会科学院出版社 | 72.00元 | — | 1 |
| 5 | 欧·亨利反转故事集 | 欧·亨利 | 文汇出版社 | 39.00元 | 8.5 | 1 |

> 注：第 1、4 条评分在源站为空，均按空串落盘；价格为源站原始文本（部分带“元”、部分为纯数字）。

### 2. 登录态三阶段对照（`output/task3_compare.csv`）

| 阶段 | 是否登录 | 最终 URL | 判定依据 |
| --- | --- | --- | --- |
| 阶段一 登录保存 | True | `http://47.94.134.73/` | 提交后出现「退出登录」，`storage_state` 已存盘 |
| 阶段二 复用访问 | True | `http://47.94.134.73/` | 加载 state 文件后直接进入首页并显示「退出登录」 |
| 阶段三 无 Cookie 对照 | False | `http://47.94.134.73/login` | 空白上下文访问首页被重定向回 `/login` |

## 六、项目结构

```text
lab12/
├── config.py                     站点、超时、演示账号（可用环境变量覆盖）、STATE_FILE 路径
├── browser_utils.py              日志落盘、浏览器/上下文、save_csv()
├── task1_pagination_quotes.py    任务1：点击 Next 与 /page/N/ 两种翻页
├── task2_infinite_scroll.py      任务2：滚动加载 + 高度判据 + 去重
├── task3_login_cookie.py         任务3：登录保存、复用验证、无 Cookie 对照
├── task4_books_crawler.py        任务4：Stealth + 登录态 + 分页采集新书列表
├── main.py                       一键运行入口：依次执行任务1~4
├── make_shots.py                 由真实源码/日志/CSV 渲染报告截图
├── requirements.txt              playwright>=1.66.0、playwright-stealth>=2.0.3、Pillow>=10.0.0
├── output/
│   ├── books.csv                 新书列表 547 条 × 13 列
│   ├── quotes_next.csv           点击翻页名言 100 条 × 5 列
│   ├── quotes_scroll.csv         滚动加载名言 100 条 × 4 列
│   ├── task1_url_pattern.csv     URL 规律翻页每页统计
│   ├── task1_compare.csv         两种翻页方式结果对照
│   ├── task2_scroll_rounds.csv   滚动每轮高度/条目/新增/累计
│   ├── task3_compare.csv         登录态三阶段对照
│   ├── task4_pages.csv           新书列表每页条数/新增/累计
│   ├── login_state.json          登录态（敏感凭据，已 .gitignore，不入库）
│   └── run_task1.txt ~ run_task4.txt、run_all.txt、run_summary.txt  运行日志
├── images/                       16 张截图（01~16，见下表）
├── README.md                     本文件
├── REPORT.md                     实验报告（Markdown 版）
└── 实验报告-12-洪英杰-112404150212.docx   实验报告（Word 版，已插入截图）
```

## 七、运行方式

```bash
# 1. 安装依赖（本次实验使用 C 盘 Python 3.10.8）
python -m pip install -r lab12/requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 2. 配置教学平台演示账号（不写入代码仓库；未设置时使用课程提供的演示账号）
#    PowerShell: $env:LAB12_USER = "你的账号"; $env:LAB12_PASS = "你的密码"

# 3. 一键运行全部任务（任务3 为有头模式，会短暂弹出浏览器窗口）
cd lab12
python main.py

# 也可单独运行某个任务
python task1_pagination_quotes.py   # quotes 两种翻页 -> output/quotes_next.csv 等
python task2_infinite_scroll.py     # 无限滚动 -> output/quotes_scroll.csv
python task3_login_cookie.py        # 登录保存 -> output/login_state.json（随后被任务4 复用）
python task4_books_crawler.py       # 新书列表 55 页 -> output/books.csv
python make_shots.py                # 重新生成报告截图（需先运行 main.py）

# 首次运行若未登录过，需保证任务3 先于任务4 运行（main.py 已按此顺序）
```

> 复现提示：任务 3、4 依赖 `output/login_state.json` 与站点实时数据，页数与记录数（本次 55 页 547 条）可能随平台数据更新而变化，脚本已动态读取总页数、不写死页数。

## 八、截图清单（`images/`）

> 所有截图统一保存在 `images/`，文件名前缀与报告章节一一对应；`03`、`06`、`09`、`10`、`14` 为 Playwright 真实浏览器截图，其余为真实终端日志、源码或 CSV 渲染。

| 文件 | 内容 | 对应报告 |
| --- | --- | --- |
| `01_task1_code.png` | 任务1 核心代码 `crawl_by_click()` 与 `crawl_by_url()` | 图1 |
| `02_task1_result.png` | 任务1 两种翻页方式运行输出 | 图2 |
| `03_task1_quotes_page.png` | 任务1 quotes.toscrape.com 第 1 页真实页面截图 | 图3 |
| `04_task2_code.png` | 任务2 核心代码 `collect_by_scroll()` | 图4 |
| `05_task2_result.png` | 任务2 无限滚动加载运行输出（11 轮） | 图5 |
| `06_task2_scroll_page.png` | 任务2 滚动到底部后的页面截图 | 图6 |
| `07_task3_login_code.png` | 任务3 核心代码 `login_and_save()` 与 `reuse_and_verify()` | 图7 |
| `08_task3_result.png` | 任务3 三阶段登录态验证运行输出 | 图8 |
| `09_task3_login_page.png` | 任务3 教学平台登录页真实截图 | 图9 |
| `10_task3_logged_home.png` | 任务3 登录成功后首页截图 | 图10 |
| `11_task4_books_code.png` | 任务4 核心代码 `parse_rows()` 与 `crawl_books()` | 图11 |
| `12_task4_result.png` | 任务4 登录态分页采集运行输出（55 页 547 条） | 图12 |
| `13_task4_books_table.png` | 任务4 新书列表采集结果前 10 条（共 547 条） | 图13 |
| `14_task4_books_page.png` | 任务4 登录后新书列表页真实截图 | 图14 |
| `15_output_files.png` | `output/` 结果文件清单 | 图15 |
| `16_main_all.png` | `main.py` 一键运行汇总 | 图16 |

## 九、合规说明

- 教学平台 `http://47.94.134.73` 为课程提供的练习平台，仅使用教师分配的演示账号登录并采集公开的练习数据，不采集任何个人隐私信息；
- `output/login_state.json` 含 session Cookie，已加入 `.gitignore`，不随仓库提交；日志只记录 Cookie 名称、域名与条数，不打印值；演示账号密码支持环境变量覆盖；
- quotes.toscrape.com 为公开教学练习站，按页顺序访问、未并发高频请求，采集结果仅用于课程实验。
