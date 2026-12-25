# 实验8 Playwright 综合实践二：元素定位、交互与动态数据抓取

- 姓名：洪英杰
- 学号：112404150212
- 班级：软件工程1242班
- 课程：大数据采集与处理
- 指导教师：李芬芬
- 实验内容：Playwright 四种元素定位方式（CSS / XPath / 语义化 / 批量）、文本/属性/批量内容提取、输入/下拉/勾选/悬停/提交等页面交互、动态 JS 页面等待策略、百度图片滚动加载验证、电影列表站 10 页 100 条增量采集并保存 CSV

## 一、实验目标

1. 掌握 Playwright 四种元素定位方式：CSS 选择器、XPath、语义化定位（`get_by_role`）、多元素批量定位（`locator("a")`），并统一用 `count()` 验证命中数量；
2. 掌握文本、属性与批量数据的提取方法：`inner_text()`、`text_content()`、`get_attribute()`、`input_value()`、`all_text_contents()`、`evaluate_all()`；
3. 掌握页面交互操作：`fill()` 输入、`select_option(label=...)` 下拉选择、`check()` / `is_checked()` 复选框、`hover()` 悬停、`click()` 提交，并验证表单提交结果；
4. 理解四类等待策略的适用场景：`goto(wait_until=...)`、`wait_for_selector()`、`wait_for_function()`、`wait_for_timeout()`，以及 Playwright 的自动等待机制；
5. 完成两个动态页面采集场景：百度图片滚动加载（`mouse.wheel` 触发懒加载，按渲染尺寸过滤有效大图）与电影列表站（`ssr1.scrape.center`）翻页增量爬取，结果去重后保存为 CSV。

## 二、实验环境

| 项目 | 内容 |
| --- | --- |
| 操作系统 | Windows 11 |
| 开发语言 | Python 3.10.8（`C:\Users\shihen\AppData\Local\Programs\Python\Python310\python.exe`） |
| 依赖包 | playwright 1.66.1（`sync_playwright` 同步 API）、csv（标准库）、Pillow 12.2.0（渲染报告截图）；`requirements.txt`：playwright>=1.66.0、Pillow>=10.0.0 |
| 浏览器内核 | Chromium 161.0.8219.4，安装目录 `D:\ms-playwright`（`config.py` 导入时统一设置 `PLAYWRIGHT_BROWSERS_PATH`） |
| 编辑器 | PyCharm 2026.2.3（`lab08/` 工程） |
| 测试页面 | 百度首页、百度图片搜索、`https://ssr1.scrape.center/`、本地表单页 `lab08/form_demo.html` |
| 输出位置 | `lab08/output/`（10 个 CSV 与运行日志）、`lab08/images/`（17 张截图） |

## 三、实验步骤

| 步骤 | 内容 | 产出 |
| --- | --- | --- |
| 1 | 阅读实践8 指导书，确认 4 个任务、验收要求与站点可用性 | 任务清单与探测记录 |
| 2 | 在 `lab08/` 下搭建工程：`config.py` 配置路径/URL/超时/内核目录，`browser_utils.py` 封装日志落盘、浏览器启动与 `save_csv()`，4 个任务脚本 + `main.py` + `make_shots.py` | 可运行的项目骨架 |
| 3 | 任务1：百度首页四种定位练习，`count()` 统计命中数，并探测失效的历史选择器 | `output/task1_locators.csv`、截图 01~03 |
| 4 | 任务2：文本 / 属性 / 批量提取，落盘导航文本与全部链接地址 | `output/task2_*.csv`、截图 04~05 |
| 5 | 任务3：编写本地表单页 `form_demo.html`，用 `file:///` 打开并完成输入、下拉、勾选、悬停、提交 | `output/task3_form.csv`、截图 06~09 |
| 6 | 任务4（1）：百度图片滚动加载，3 次 `mouse.wheel(0, 1500)` 后按 `naturalWidth>=200 && naturalHeight>=150` 统计有效大图 | `output/task4_scroll.csv`、截图 10~11 |
| 7 | 任务4（2）：电影列表站逐页解析 `.el-card`，等首条标题变化再翻页，集合去重，翻 10 页 | `output/movies.csv`、`task4_movies_pages.csv`、截图 12~15 |
| 8 | `main.py` 一键运行 4 个任务，`make_shots.py` 由真实源码/日志/CSV 渲染截图 | `output/run_all.txt`、截图 16~17 |
| 9 | 整理 README / REPORT 与 Word 报告，检查 git 状态并提交推送 | 报告文档 + Git 提交 |

## 四、验收标准与结果

| 任务 | 应达到的结果 | 实际结果 |
| --- | --- | --- |
| 1 Locator 定位 | 四种定位方式各验证命中数量 | CSS `#kw` 1 个、XPath `//*[@id='kw']` 1 个、语义化按钮 1 个、批量 `locator("a")` **71** 个；历史选择器 `#su`、`#chat-submit-button` 为 0，`#ci-submit-button` 为 1 |
| 2 内容提取 | 文本、属性、批量三类提取均成功 | 按钮文本「百度一下」；输入框 `inner_text`/`text_content` 均为空串、`input_value` 可读值；`placeholder` 为动态热搜词「普京：希望与乌克兰永久和平」；`name=wd`；导航 **21** 条、带 `href` 链接 **69** 条 |
| 3 页面交互 | 输入、下拉、勾选、悬停、提交完整执行 | 输入值 `zhangsan`；下拉按 label 选「上海」→ `value=shanghai`；复选框 `True`；提交结果：`提交成功：用户名=zhangsan，城市=上海（value=shanghai），已同意协议=true` |
| 4 动态页面 + CSV | 滚动加载/翻页增量爬取并保存 CSV | 百度图片有效大图 45 → 89 → 124 → **172** 张（+127）；电影站 10 页 × 10 条 = **100** 条、0 重复，保存 `movies.csv`（9 列，utf-8-sig） |

## 五、结果摘要

### 1. 四种定位方式实测（`output/task1_locators.csv`）

| 定位方式 | 写法示例 | `count()` 命中 | 适用场合 |
| --- | --- | ---: | --- |
| CSS 选择器 | `#kw` | 1 | 有稳定 id 的输入框，速度快、语法简洁 |
| XPath | `xpath=//*[@id='kw']` | 1 | 与 CSS 定位同一元素，适合复杂层级/属性组合 |
| 语义化定位 | `get_by_role('button', name='百度一下')` | 1 | 按钮、链接、表单标签等语义稳定元素 |
| 多元素批量 | `locator('a')` | 71 | 一次性获取同类元素，配合 `all_text_contents()` / `nth(i)` |

### 2. 百度图片滚动加载（`output/task4_scroll.csv`）

| 阶段 | 有效大图数量 |
| --- | ---: |
| 滚动前 | 45 |
| 第 1 次滚动后 | 90 |
| 第 2 次滚动后 | 124 |
| 第 3 次滚动后 | 172 |

### 3. 电影列表站采集（`output/movies.csv`，前 5 条 / 共 100 条）

| 序号 | 书名 | 类型 | 地区 | 上映时间 | 时长 | 评分 | 页码 |
| ---: | --- | --- | --- | --- | --- | ---: | ---: |
| 1 | 霸王别姬 - Farewell My Concubine | 剧情/爱情 | 中国内地、中国香港 | 1993-07-26 | 171 分钟 | 9.5 | 1 |
| 2 | 这个杀手不太冷 - Léon | 剧情/动作/犯罪 | 法国 | 1994-09-14 | 110 分钟 | 9.5 | 1 |
| 3 | 肖申克的救赎 - The Shawshank Redemption | 剧情/犯罪 | 美国 | 1994-09-10 | 142 分钟 | 9.5 | 1 |
| 4 | 泰坦尼克号 - Titanic | 剧情/爱情/灾难 | 美国 | 1998-04-03 | 194 分钟 | 9.5 | 1 |
| 5 | 罗马假日 - Roman Holiday | 剧情/喜剧/爱情 | 美国 | 1953-08-20 | 118 分钟 | 9.5 | 1 |

> 共采集 10 页 100 条，按书名集合去重后重复 0 条，不足一页的第 10 页正常终止。

## 六、项目结构

```text
lab08/
├── config.py                     路径、URL、超时、内核目录等集中配置
├── browser_utils.py              日志落盘 capture_log()、浏览器/上下文、save_csv()
├── form_demo.html                任务3 本地表单测试页（输入/下拉/复选/提交）
├── task1_locators.py             任务1：四种 Locator 定位与 count() 验证
├── task2_extract.py              任务2：文本 / 属性 / 批量内容提取
├── task3_form_interact.py        任务3：输入 / 下拉 / 勾选 / 悬停 / 提交
├── task4_dynamic_scrape.py       任务4：图片滚动加载 + 电影站翻页增量爬取
├── main.py                       一键运行入口：依次执行任务1~4
├── make_shots.py                 由真实源码/日志/CSV 渲染报告截图
├── requirements.txt              playwright>=1.66.0、Pillow>=10.0.0
├── output/
│   ├── movies.csv                电影 100 条 × 9 列
│   ├── task1_locators.csv        四种定位方式命中统计
│   ├── task2_extract.csv         文本/属性提取结果
│   ├── task2_nav_links.csv       导航文本 21 条
│   ├── task2_hrefs.csv           全部链接地址 69 条
│   ├── task3_form.csv            交互各步骤读取值
│   ├── task4_movies_pages.csv    每页卡片数/新增/累计
│   ├── task4_scroll.csv          图片滚动各阶段大图数量
│   └── run_task1.txt ~ run_task4.txt、run_all.txt、run_summary.txt  运行日志
├── images/                       17 张截图（01~17，见下表）
├── README.md                     本文件
├── REPORT.md                     实验报告（Markdown 版）
└── 实验报告-8-洪英杰-112404150212.docx   实验报告（Word 版，已插入截图）
```

## 七、运行方式

```bash
# 1. 安装依赖（本次实验使用 C 盘 Python 3.10.8）
python -m pip install -r lab08/requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 2. 确认 Chromium 内核已存在于 D:\ms-playwright（lab07 已下载，可跳过）
#    config.py 会自动设置 PLAYWRIGHT_BROWSERS_PATH，无需手工设置

# 3. 一键运行全部任务（任务3 访问本地 form_demo.html，不依赖网络）
cd lab08
python main.py

# 也可单独运行某个任务
python task1_locators.py
python task2_extract.py
python task3_form_interact.py
python task4_dynamic_scrape.py

# 4. 重新生成报告截图（需先运行 main.py）
python make_shots.py
```

PyCharm：`Open` 选择 `lab08` 目录，解释器为 C 盘 Python 3.10.8；直接运行 `main.py` 即可复现全部结果。
若在其他机器运行，请把 `config.py` 中的 `BROWSERS_PATH` 改为本机内核目录或设置同名环境变量。

## 八、截图清单（`images/`）

> 所有截图统一保存在 `images/`，文件名前缀与报告章节一一对应；`03`、`06`、`07`、`11`、`15` 为 Playwright 真实浏览器截图，其余为真实终端日志、源码或 CSV 渲染。

| 文件 | 内容 | 对应报告 |
| --- | --- | --- |
| `01_task1_code.png` | 任务1 核心代码 `task1_locators.run()` | 图1 |
| `02_task1_result.png` | 任务1 运行输出：四种定位命中数量 | 图2 |
| `03_task1_baidu_page.png` | 任务1 百度首页真实页面截图 | 图3 |
| `04_task2_code.png` | 任务2 核心代码 `task2_extract.run()` | 图4 |
| `05_task2_result.png` | 任务2 运行输出：文本 / 属性 / 批量提取结果 | 图5 |
| `06_task3_form_before.png` | 任务3 填写完成、悬停提交按钮时的表单页 | 图6 |
| `07_task3_form_after.png` | 任务3 提交成功后的表单页 | 图7 |
| `08_task3_code.png` | 任务3 核心代码 `task3_form_interact.run()` | 图8 |
| `09_task3_result.png` | 任务3 运行输出：各步骤读取值与提交结果 | 图9 |
| `10_task4_scroll_result.png` | 任务4（1）百度图片滚动加载运行输出 | 图10 |
| `11_task4_scroll_page.png` | 任务4（1）百度图片滚动加载后的页面截图 | 图11 |
| `12_task4_movies_code.png` | 任务4（2）核心代码 `parse_card()` 与 `crawl_pages()` | 图12 |
| `13_task4_movies_result.png` | 任务4（2）电影列表站逐页采集运行输出 | 图13 |
| `14_movies_table.png` | 电影列表站采集结果前 10 条（共 100 条） | 图14 |
| `15_task4_movies_page.png` | 电影列表站第 1 页真实页面截图 | 图15 |
| `16_output_files.png` | `output/` 结果文件清单 | 图16 |
| `17_main_all.png` | `main.py` 一键运行汇总 | 图17 |

## 九、合规说明

- 百度首页、百度图片仅用于元素定位、内容提取、滚动加载等课堂练习，不采集用户数据，图片未下载落盘；
- 电影列表站与百度页面为公开练习页面，脚本按页顺序访问、未并发高频请求，采集结果仅用于课程实验；
- 运行日志与 CSV 中不含账号、密码等敏感信息；`form_demo.html` 为本地静态页面，无后端请求。
