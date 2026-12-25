# 实验7 Playwright 实践（一）基础操作 实验报告

- 姓名：洪英杰
- 学号：112404150212
- 班级：软件工程1242班
- 课程：大数据采集与处理
- 指导教师：李芬芬
- 实验项目：实践7 Playwright 实践（一）——基础操作
- 实验时间：2026 年 12 月 25 日

## 一、实验目的与要求

### 1. 实验目的

本次实验旨在掌握 Playwright 自动化测试框架的安装与浏览器内核下载方法，学会使用 Playwright 启动浏览器、访问网页、进行页面截图与页面信息获取；理解无头模式与有头模式的区别及适用场景；理解浏览器上下文（BrowserContext）的隔离机制；并综合运用所学知识，以软科中国大学排名为例完成动态网页数据的采集，为后续数据采集与处理实践奠定基础。

### 2. 实验内容和要求

1. 完成 Playwright 的安装与配置，下载 Chromium 浏览器内核；
2. 启动浏览器与页面访问，掌握 Playwright 的基本 API 使用；
3. 对比无头模式与有头模式的区别；
4. 实现页面截图与页面信息获取；
5. 实践浏览器上下文隔离机制；
6. 实例：爬取 2020—2026 软科中国大学排名（https://www.shanghairanking.cn/rankings/bcur/2026 ）。

## 二、实验平台与环境

| 项目 | 内容 |
| --- | --- |
| 操作系统 | Windows 11 |
| 开发语言 | Python 3.10.8（`C:\Users\shihen\AppData\Local\Programs\Python\Python310\python.exe`） |
| 调用的包 | playwright 1.66.1（`sync_playwright` 同步 API）、Pillow 12.x（渲染数据预览图） |
| 浏览器内核 | Chromium 161.0.8219.4（`playwright install chromium` 下载，目录 `D:\ms-playwright`） |
| 调试和运行环境 | PyCharm 2026.2.3（`lab07/` 工程已配置解释器与 8 个运行配置）；命令行使用 C 盘 Python 3.10.8 |
| 输出位置 | `lab07/output/`（3 个排名 CSV、2 个检查 CSV、页面信息与运行日志） |
| 证据截图 | `lab07/images/`（18 张，编号 01~18 与报告图1~图18 对应） |

## 三、实验内容与完成情况

本实验在 `lab07/` 目录下搭建工程：`config.py` 集中管理路径、目标 URL、超时与内核目录；`browser_utils.py` 封装 `launch_browser()`、`new_context()` 与日志落盘 `capture_log()`；6 个任务各自对应一个可独立运行的脚本，`main.py` 依次调用 6 个任务的 `run()` 完成一键运行，`make_shots.py` 由真实源码、日志与 CSV 生成报告截图。项目结构如下：

```text
lab07/
├── config.py / browser_utils.py
├── task1_install_check.py      task2_visit_page.py
├── task3_headless_compare.py   task4_screenshot_info.py
├── task5_context_isolation.py  task6_shanghairanking.py
├── main.py / make_shots.py / requirements.txt
├── .idea/                       PyCharm 工程与 8 个运行配置
├── output/                      CSV 结果与运行日志
├── images/                      18 张截图
├── README.md / REPORT.md
└── 实验报告-7-洪英杰-112404150212.docx
```

### 1. 任务1：Playwright 安装与配置

**安装命令**（PowerShell，本次实验实际执行）：

```powershell
# 1) 安装 playwright 包（清华 PyPI 镜像）
python -m pip install playwright -i https://pypi.tuna.tsinghua.edu.cn/simple

# 2) 指定内核目录到 D 盘，并使用 npmmirror 镜像下载 Chromium
$env:PLAYWRIGHT_BROWSERS_PATH = "D:\ms-playwright"
$env:PLAYWRIGHT_DOWNLOAD_HOST = "https://npmmirror.com/mirrors/playwright"
python -m playwright install chromium
```

安装完成后，`task1_install_check.py` 不重复下载，而是做四项校验：① 当前解释器与 Python 版本；② `importlib.metadata.version("playwright")` 读取包版本；③ 列出内核目录与 `python -m playwright install --list` 的官方输出；④ 通过 `p.chromium.executable_path` 定位可执行文件并实际启动一次 Chromium 读取版本号。

> 说明：参考资料中的 `playwright.__version__` 在 1.66.1 中并不存在，直接访问会报 `AttributeError`，因此改用标准库 `importlib.metadata.version("playwright")` 读取版本。

**运行结果**（`output/run_task1.txt`）：

- Python 3.10.8；playwright **1.66.1**；内核目录 `D:\ms-playwright` 存在；
- 内核目录包含 `chromium-1260`、`chromium_headless_shell-1260`、`ffmpeg-1013`、`winldd-1007`；
- `playwright install --list` 输出 Playwright version 1.66.1，并列出上述 4 个组件路径；
- Chromium 可执行文件 `D:\ms-playwright\chromium-1260\chrome-win64\chrome.exe` 存在，实际启动版本 **161.0.8219.4**。

![图1 任务1 版本与内核校验输出](images/01_task1_version.png)

**完成情况**：✔ 已安装并验证，`launch()` 可正常拉起 Chromium。

---

### 2. 任务2：启动浏览器与页面访问

**实现思路**：使用 `sync_playwright()` 启动驱动进程，`p.chromium.launch(headless=False)` 以有头模式启动浏览器，`browser.new_page()` 在默认上下文中新建页面，`page.goto()` 访问百度首页，分别用 `page.title()` 与 `page.url` 读取标题和地址。

**关键代码**（完整代码见 `lab07/task2_visit_page.py`）：

```python
with sync_playwright() as p:
    # headless=False：有头模式，运行时会看到弹出的 Chromium 窗口
    browser = launch_browser(p, headless=False)
    page = browser.new_page()          # 在默认上下文中新建页面
    print(f"浏览器版本：{browser.version}")
    page.goto(BAIDU_URL, wait_until="load", timeout=NAV_TIMEOUT)
    print(f"页面标题：{page.title()}")
    print(f"当前URL ：{page.url}")
    print(f"页面源码长度：{len(page.content())}")
    page.screenshot(path=str(IMAGE_DIR / "04_task2_baidu_page.png"))
    browser.close()
```

**运行结果**（`output/run_task2.txt`）：

- 浏览器版本：161.0.8219.4；访问地址：`https://www.baidu.com`；
- 页面标题：**百度一下，你就知道**；
- 当前 URL：**https://www.baidu.com/**；
- 页面源码长度：**716799** 个字符；页面截图保存为 `images/04_task2_baidu_page.png`。

![图2 任务2 核心代码](images/02_task2_code.png)

![图3 任务2 运行输出](images/03_task2_result.png)

![图4 任务2 有头模式访问百度首页截图](images/04_task2_baidu_page.png)

**完成情况**：✔ Browser → BrowserContext → Page 三层对象均正常工作。

---

### 3. 任务3：无头模式与有头模式对比

**实现思路**：把“启动浏览器 → 新建页面 → 访问百度 → 读取标题与 URL”封装为 `run_once(p, headless)`，分别以 `headless=True` 和 `headless=False` 各执行一次，用 `time.perf_counter()` 统计从启动到页面加载完成的耗时，并把两次结果写入 `output/task3_compare.csv`。

**关键代码**（完整代码见 `lab07/task3_headless_compare.py`）：

```python
def run_once(p, headless: bool) -> dict:
    label = "无头模式" if headless else "有头模式"
    start = time.perf_counter()
    browser = launch_browser(p, headless=headless)
    page = browser.new_page()
    page.goto(BAIDU_URL, wait_until="load", timeout=NAV_TIMEOUT)
    title, url = page.title(), page.url
    elapsed = time.perf_counter() - start
    browser.close()
    return {"模式": label, "headless": headless, "页面标题": title,
            "当前URL": url, "启动并加载耗时(s)": f"{elapsed:.2f}"}
```

**运行结果**（`output/run_task3.txt`、`output/task3_compare.csv`）：

| 对比维度 | 无头模式 `headless=True` | 有头模式 `headless=False` |
| --- | --- | --- |
| 是否显示窗口 | 不显示，后台运行 | 显示完整 Chromium 窗口 |
| 页面标题 | 百度一下，你就知道 | 百度一下，你就知道 |
| 当前 URL | https://www.baidu.com/ | https://www.baidu.com/ |
| 浏览器版本 | 161.0.8219.4 | 161.0.8219.4 |
| 启动并加载耗时（本次实测） | **1.18 s** | **1.39 s** |
| 适用场景 | 服务器批量采集、CI 环境 | 调试定位、课堂演示、需要真实渲染特征 |

两种模式返回的页面标题与 URL 完全一致，验证了“只差 `launch()` 的一个参数，API 行为一致”；有头模式多出窗口创建与真实 GPU/插件加载开销，因此本次实测启动略慢。

![图5 任务3 无头/有头模式运行输出对比](images/05_task3_compare.png)

**完成情况**：✔ 两种模式各运行一次，差异与实测数据已记录。

---

### 4. 任务4：页面截图与页面信息获取

**实现思路**：访问百度首页并等待 `networkidle`，读取标题、URL、`len(page.content())` 与页面滚动高度；调用 `page.screenshot(full_page=True)` 保存整页截图；元素截图前先用 `count()` 探测候选选择器，确认命中后再截图。为避免“整页截图与视口一样高”看不出差异，本任务使用 1280×600 的较矮视口。

**关键代码**（完整代码见 `lab07/task4_screenshot_info.py`）：

```python
page.goto(BAIDU_URL, wait_until="load", timeout=NAV_TIMEOUT)
page.wait_for_load_state("networkidle", timeout=WAIT_TIMEOUT)
print("页面标题：", page.title())
print("当前URL：", page.url)
print("页面源码长度：", len(page.content()))

# 整页截图：必须显式指定 full_page=True
page.screenshot(path="images/08_baidu_full.png", full_page=True)

# 元素截图：先用 count() 确认选择器是否命中
for selector in ["#chat-submit-button", "#su", "#ci-submit-button"]:
    print(selector, page.locator(selector).count())
btn = page.get_by_role("button", name="百度一下")
if btn.count():
    btn.first.screenshot(path="images/09_baidu_search_btn.png")
```

**选择器探测结果**：

| 选择器 | 命中数量 | 说明 |
| --- | ---: | --- |
| `#chat-submit-button` | 0 | 参考资料中的旧 id，百度首页已改版，选择器失效 |
| `#su` | 0 | 历史版本搜索按钮 id，同样失效 |
| `#ci-submit-button` | 1 | 当前版本搜索按钮 id |
| `get_by_role("button", name="百度一下")` | 1 | 语义定位，按角色与可访问名称匹配，最稳定 |

**运行结果**（`output/run_task4.txt`、`output/task4_page_info.txt`）：

- 页面标题：百度一下，你就知道；URL：`https://www.baidu.com/`；源码长度：**716549**；
- 视口高度 600，页面滚动高度 **768**；
- 整页截图 `images/08_baidu_full.png`，尺寸 **1280×768**（大于视口高度，证明 `full_page=True` 生效）；
- 搜索按钮元素截图 `images/09_baidu_search_btn.png`，尺寸 **108×44**。

![图6 任务4 核心代码](images/06_task4_code.png)

![图7 任务4 运行输出：页面信息与选择器命中数量](images/07_task4_result.png)

![图8 百度首页整页截图（1280×768）](images/08_baidu_full.png)

![图9 百度搜索按钮元素截图（108×44）](images/09_baidu_search_btn.png)

**完成情况**：✔ 已生成整页截图与元素截图，页面标题、URL、源码长度均读取成功。

---

### 5. 任务5：浏览器上下文隔离机制实践

**实现思路**：`browser.new_context()` 创建的每个上下文相当于独立的“隐身会话”，Cookie、localStorage、缓存各自隔离。本任务创建 `ctx1`、`ctx2` 两个上下文：在 `ctx1` 的 `page1` 中通过 `document.cookie` 写入 `user=zhangsan`；再在 `ctx1` 内新开 `page1b`（验证同上下文共享），在 `ctx2` 中打开 `page2`（验证跨上下文隔离）；最后分别读取 `context.cookies()` 与页面内 `document.cookie`。

**关键代码**（完整代码见 `lab07/task5_context_isolation.py`）：

```python
ctx1, ctx2 = browser.new_context(), browser.new_context()

page1 = ctx1.new_page()
page1.goto(BAIDU_URL, wait_until="load", timeout=NAV_TIMEOUT)
page1.evaluate("() => { document.cookie = 'user=zhangsan; path=/'; }")

page1b = ctx1.new_page()                 # 同一上下文内的新页面
page1b.goto(BAIDU_URL, wait_until="load", timeout=NAV_TIMEOUT)

page2 = ctx2.new_page()                  # 另一个上下文
page2.goto(BAIDU_URL, wait_until="load", timeout=NAV_TIMEOUT)

c1 = {c["name"]: c["value"] for c in ctx1.cookies()}
c2 = {c["name"]: c["value"] for c in ctx2.cookies()}
print("ctx1 是否有 user：", "user" in c1)   # True
print("ctx2 是否有 user：", "user" in c2)   # False
```

**运行结果**（`output/run_task5.txt`、`output/task5_cookies.csv`）：

| 上下文 | 页面 | Cookie 数量 | 是否含 user | user 值 | BIDUPSID | document.cookie 含 user |
| --- | --- | ---: | --- | --- | --- | --- |
| ctx1 | page1（写入 user） | 10 | True | zhangsan | 30FF63149158AEAA771C1C416F5D95CE | True |
| ctx1 | page1b（同上下文新页面） | 10 | True | zhangsan | 30FF63149158AEAA771C1C416F5D95CE | True |
| ctx2 | page2（另一上下文） | 9 | False | — | DEEF56726517DD1391F5C1F64294D9C6 | False |

**结果分析**：

1. `ctx1` 写入的 `user=zhangsan` 在 `ctx1` 内可见：`page1` 与同上下文新开的 `page1b` 的 `document.cookie` 都包含 `user=zhangsan`，说明同一上下文内部共享 Cookie；
2. `ctx2` 的 `context.cookies()` 与 `document.cookie` 都读不到 `user`，证明两个上下文之间 Cookie 互不可见，隔离生效；
3. `ctx2` 的 Cookie 列表并不为空（9 条），它包含百度页面加载时自行写入的 `BIDUPSID`、`PSTM` 等匿名标识，且 `BIDUPSID` 与 `ctx1` 的值不同。因此判断隔离是否生效不能看“Cookie 列表是否为空”，而应检查手动写入的那条 `user` 是否跨上下文泄漏。

![图10 任务5 核心代码](images/10_task5_code.png)

![图11 任务5 运行输出：两个上下文的 Cookie 对比](images/11_task5_result.png)

**完成情况**：✔ 已通过两个上下文证明 Cookie 互不可见，并解释匿名 Cookie 造成的误判点。

---

### 6. 任务6：实例——爬取 2020—2026 软科中国大学排名

**难点分析**：软科排名页面的表格由 JavaScript 动态渲染，直接用 `requests` 请求 HTML 拿不到表格数据，必须让浏览器把表格画出来再取。等待分两步：先用 `page.wait_for_selector("table")` 等表格元素出现，再用 `page.wait_for_function("() => document.querySelectorAll('table tbody tr').length > 0")` 确认首行已经有数据，避免“元素存在但内容为空”。

**关键代码**（完整代码见 `lab07/task6_shanghairanking.py`）：

```python
def collect_year(page, year: int) -> list[dict]:
    page.goto(RANKING_URL.format(year=year), wait_until="domcontentloaded", timeout=NAV_TIMEOUT)
    # 第一步：等 table 元素出现
    page.wait_for_selector("table", timeout=WAIT_TIMEOUT)
    # 第二步：等 tbody 中确实出现了数据行
    page.wait_for_function(
        "() => document.querySelectorAll('table tbody tr').length > 0",
        timeout=WAIT_TIMEOUT,
    )
    raw_rows = page.evaluate("""() => Array.from(document.querySelectorAll('table tbody tr'))
        .map(tr => Array.from(tr.querySelectorAll('td')).map(x => x.innerText))""")
    records = []
    for cells in raw_rows:
        school_cn, school_en, tags = parse_school(cells[1])
        records.append({"year": year, "rank": cells[0].strip(), "school_cn": school_cn,
                        "school_en": school_en, "tags": tags, "region": cells[2].strip(),
                        "type": cells[3].strip(), "score": cells[4].strip(),
                        "level_score": cells[5].strip()})
    return records
```

**字段解析**：学校单元格的 `innerText` 形如 `清华大学\nTsinghua University\n\n双一流/985/211`，`parse_school()` 按行拆分：第一行为中文校名，第二行若为纯 ASCII 则为英文校名，其余为办学层次标签（如“双一流/985/211”），从而得到 9 个结构化字段：`year, rank, school_cn, school_en, tags, region, type, score, level_score`。

**采集结果**：

- 2020—2026 每年首页均提取 **30 条**；共访问 7 个年度页面，保存 2026 首页 30 条、2026 前 10 名、2020—2026 各年前 10 名（**70 条**）；
- 2026 主榜前 10 名与实验指导书表4 **10/10 一致**（排名、学校名称、地区、类型、总分均一致）。

**2026 软科中国大学排名（主榜）前 10 名**：

| 排名 | 学校名称 | 地区 | 类型 | 总分 | 办学层次 |
| ---: | --- | --- | --- | ---: | ---: |
| 1 | 清华大学 | 北京 | 综合 | 1087.1 | 36.2 |
| 2 | 北京大学 | 北京 | 综合 | 1036.3 | 35.0 |
| 3 | 浙江大学 | 浙江 | 综合 | 895.6 | 34.9 |
| 4 | 上海交通大学 | 上海 | 综合 | 894.2 | 35.7 |
| 5 | 复旦大学 | 上海 | 综合 | 792.4 | 36.8 |
| 6 | 南京大学 | 江苏 | 综合 | 708.5 | 36.8 |
| 7 | 中国科学技术大学 | 安徽 | 理工 | 653.1 | 40.0 |
| 8 | 武汉大学 | 湖北 | 综合 | 638.7 | 32.3 |
| 9 | 华中科技大学 | 湖北 | 综合 | 638.0 | 32.6 |
| 10 | 西安交通大学 | 陕西 | 综合 | 620.8 | 33.2 |

**2020—2026 各年前三名对比**：

| 年度 | 第 1 名 | 第 2 名 | 第 3 名 |
| --- | --- | --- | --- |
| 2020 | 清华大学 852.5 | 北京大学 746.7 | 浙江大学 649.2 |
| 2021 | 清华大学 969.2 | 北京大学 855.3 | 浙江大学 768.7 |
| 2022 | 清华大学 999.4 | 北京大学 912.5 | 浙江大学 825.3 |
| 2023 | 清华大学 1004.1 | 北京大学 910.5 | 浙江大学 822.9 |
| 2024 | 清华大学 992.6 | 北京大学 898.6 | 浙江大学 793.8 |
| 2025 | 清华大学 1076.1 | 北京大学 1027.7 | 浙江大学 868.9 |
| 2026 | 清华大学 1087.1 | 北京大学 1036.3 | 浙江大学 895.6 |

**趋势说明**：2020—2026 七年间，前三名始终是清华大学、北京大学、浙江大学；三校总分从 2020 年到 2023 年持续上升，2024 年略有回落，2025 年起明显回升，2026 年三校总分均为七年最高（清华 1087.1、北大 1036.3、浙大 895.6）。

![图12 任务6 核心代码：parse_school() 与 collect_year()](images/12_task6_code.png)

![图13 任务6 运行输出：2026 主榜前 10 与核对结果](images/13_task6_result.png)

![图14 2026 软科中国大学排名（主榜）前 10 名数据表](images/14_shanghairanking_2026_top10.png)

![图15 2020—2026 软科中国大学排名（主榜）前三名对比](images/15_shanghairanking_2020_2026_top3.png)

![图16 软科 2026 主榜页面截图](images/16_shanghairanking_2026_page.png)

**完成情况**：✔ 已采集 2020—2026 共 7 个年度数据，2026 前 10 名与指导书表4 完全一致。

---

### 7. 一键运行与输出文件

`main.py` 依次调用任务1~6 的 `run()`，把每个任务的输出同时写入 `output/run_taskN.txt` 与总日志 `output/run_all.txt`，并在末尾输出汇总 `output/run_summary.txt`。本次运行 6 个任务全部成功，退出状态成功。

![图17 output 结果文件清单](images/17_output_files.png)

![图18 main.py 一键运行汇总](images/18_main_all.png)

## 四、遇到的问题和解决方法

1. **问题**：参考资料中百度搜索按钮选择器 `#chat-submit-button` 在任务4 中 `count()` 为 0，元素截图无法命中。
   **原因**：百度首页改版，搜索按钮 id 改为 `ci-submit-button`。
   **解决**：截图前先用 `count()` 探测多个候选选择器（`#chat-submit-button`、`#su`、`#ci-submit-button`），确认当前 id 为 `#ci-submit-button`；同时改用语义定位 `get_by_role("button", name="百度一下")` 作为兜底，命中数量为 1，成功截取 108×44 的按钮图。

2. **问题**：直接按元素定位软科排名表格时找不到元素，或表格存在但 `tbody tr` 为空。
   **原因**：排名表格由 JavaScript 异步渲染，`domcontentloaded` 时表格尚未画出来。
   **解决**：使用两级等待——`wait_for_selector("table")` 等表格容器出现，`wait_for_function("() => document.querySelectorAll('table tbody tr').length > 0")` 等数据行真正出现；稳定提取每年 30 条数据。

3. **问题**：按“Cookie 列表是否为空”判断上下文隔离时，发现 `ctx2` 的 Cookie 列表并不为空，容易误判隔离失败。
   **原因**：百度页面加载时会自行写入 `BIDUPSID`、`PSTM` 等匿名 Cookie。
   **解决**：改为检查手动写入的 `user=zhangsan` 是否存在；同时记录两个上下文的 `BIDUPSID` 值，发现二者不同（`30FF...95CE` 与 `DEEF...D9C6`），说明两个上下文各自独立，隔离确实生效。

4. **问题**：内核下载到 `D:\ms-playwright` 后，直接运行脚本可能报找不到浏览器可执行文件。
   **原因**：Playwright 默认在用户目录的缓存中查找内核，安装时与运行时的 `PLAYWRIGHT_BROWSERS_PATH` 不一致。
   **解决**：安装时设置该环境变量；同时在 `config.py` 导入阶段统一设置 `os.environ["PLAYWRIGHT_BROWSERS_PATH"]`，保证命令行与 PyCharm 运行时一致；PyCharm 运行配置中也写入了同名环境变量。

5. **问题**：`playwright.__version__` 读取版本号时报 `AttributeError`。
   **原因**：playwright 1.66.1 包未导出 `__version__` 属性（参考资料中的写法不适用于该版本）。
   **解决**：改用标准库 `importlib.metadata.version("playwright")`，得到 1.66.1。

6. **问题**：任务4 最初在 1440×900 视口下整页截图也是 1440×900，与视口截图看不出区别。
   **原因**：百度首页内容高度恰好等于视口高度，`full_page=True` 生效但无额外内容可截。
   **解决**：任务4 改用 1280×600 的较矮视口，测得页面滚动高度 768，整页截图输出 1280×768，直观验证 `full_page=True` 的作用。

## 五、未解决的问题

- 软科排名主榜共 590 所高校，本实验按任务要求只采集每个年度首页的 30 条并取前 10 名，未继续翻页采集全部高校；翻页与终止条件的处理将在后续实践（分页、滚动加载与 Cookie 持久化）中学习。
- 软科页面与百度首页的结构可能随站点改版变化，脚本中的选择器与等待条件需在页面改版后重新核对。

## 六、本次实验用到的重要知识点或代码

1. **`sync_playwright`**：Playwright 同步 API 的上下文管理器。`with sync_playwright() as p:` 负责启动与关闭浏览器驱动进程，退出 `with` 块时自动清理；同步写法与过程式编程习惯一致，调试调用栈直观。
2. **对象层级**：`Playwright → Browser → BrowserContext → Page`。`p.chromium.launch()` 启动浏览器进程得到 `Browser`；`browser.new_context()` 创建相互隔离的会话上下文；`context.new_page()` 或 `browser.new_page()` 新建页面；页面上的 `goto()`、`locator()`、`screenshot()` 等 API 均作用于 `Page`。
3. **`chromium.launch(headless=True/False)`**：启动 Chromium。`headless=True` 为无头模式，不显示窗口、后台运行、启动快、资源占用低，适合服务器批量采集与 CI；`headless=False` 为有头模式，显示浏览器窗口，便于观察页面状态、调试定位与课堂演示。
4. **`page.goto(url)`**：导航到指定 URL。`wait_until` 控制返回时机（`commit`、`domcontentloaded`、`load`、`networkidle`），`timeout` 设置超时毫秒数；动态页面可配合 `wait_for_load_state("networkidle")` 等待网络空闲。
5. **`page.screenshot(path=..., full_page=...)`**：页面截图。默认只截当前视口，`full_page=True` 截取整个可滚动页面；对已定位的元素调用 `locator.screenshot()` 可截取元素本身，调用前应先用 `count()` 确认选择器命中，避免超时。
6. **`page.wait_for_selector(selector)` 与 `page.wait_for_load_state(state)`**：前者等待某个元素出现且可见，属于元素级等待，最常用；后者等待页面加载状态（`load`、`domcontentloaded`、`networkidle`），属于页面级等待。对异步渲染的表格，还应配合 `wait_for_function()` 等待数据行真正出现。
7. **浏览器上下文隔离**：`BrowserContext` 相当于独立的隐身会话，不同上下文之间的 Cookie、localStorage、缓存互不可见，一个浏览器可同时打开多个上下文，是多账号并行采集的基础。验证隔离时应检查手动写入的 Cookie 是否跨上下文泄漏，而不是看 Cookie 列表是否为空（站点可能自行写入匿名 Cookie）。

## 七、实验结论

1. 完成了 Playwright 1.66.1 与 Chromium 161.0.8219.4 的安装配置，内核安装在 `D:\ms-playwright`，`playwright install --list` 可正确列出 4 个组件，`launch()` 可正常启动；
2. 使用 `sync_playwright` 成功启动浏览器访问百度首页，得到标题“百度一下，你就知道”与 URL `https://www.baidu.com/`，验证了 Browser → BrowserContext → Page 三层对象的工作方式；
3. 无头模式与有头模式对同一段代码返回完全一致的页面信息，本次实测无头模式启动加载 1.18 s、有头模式 1.39 s，差异集中在是否显示窗口与资源占用；
4. 使用 `full_page=True` 得到 1280×768 的整页截图（视口 600），使用语义定位得到 108×44 的搜索按钮元素截图；同时验证了百度搜索按钮旧 id `#chat-submit-button` 已失效，`count()` 探测与 `get_by_role()` 语义定位更稳定；
5. 通过两个 BrowserContext 证明 Cookie 隔离生效：`ctx1` 写入的 `user=zhangsan` 在 `ctx2` 中不可见，且两个上下文的 `BIDUPSID` 不同；同上下文内新页面可共享 Cookie；
6. 通过“等 `table` 出现 + 等 `tbody tr` 有数据”的两级等待，成功采集软科 2020—2026 七个年度排名数据，2026 主榜前 10 名与指导书表4 完全一致（10/10），并落盘为 3 个结构化 CSV 文件。实验达到了预期目标。

## 八、截图清单

| 编号 | 文件 | 说明 |
| --- | --- | --- |
| 图1 | `images/01_task1_version.png` | 任务1 版本与内核校验输出 |
| 图2 | `images/02_task2_code.png` | 任务2 核心代码 |
| 图3 | `images/03_task2_result.png` | 任务2 运行输出 |
| 图4 | `images/04_task2_baidu_page.png` | 任务2 百度首页页面截图 |
| 图5 | `images/05_task3_compare.png` | 任务3 无头/有头模式对比输出 |
| 图6 | `images/06_task4_code.png` | 任务4 核心代码 |
| 图7 | `images/07_task4_result.png` | 任务4 运行输出 |
| 图8 | `images/08_baidu_full.png` | 百度首页整页截图（1280×768） |
| 图9 | `images/09_baidu_search_btn.png` | 搜索按钮元素截图（108×44） |
| 图10 | `images/10_task5_code.png` | 任务5 核心代码 |
| 图11 | `images/11_task5_result.png` | 任务5 上下文 Cookie 对比输出 |
| 图12 | `images/12_task6_code.png` | 任务6 核心代码 |
| 图13 | `images/13_task6_result.png` | 任务6 2026 主榜前 10 输出 |
| 图14 | `images/14_shanghairanking_2026_top10.png` | 2026 主榜前 10 名数据表 |
| 图15 | `images/15_shanghairanking_2020_2026_top3.png` | 2020—2026 各年前三名对比表 |
| 图16 | `images/16_shanghairanking_2026_page.png` | 软科 2026 主榜页面截图 |
| 图17 | `images/17_output_files.png` | output 结果文件清单 |
| 图18 | `images/18_main_all.png` | main.py 一键运行汇总 |
