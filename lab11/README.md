# 实验11 Playwright 综合实践三：反爬隐身与指纹伪装

- 姓名：洪英杰
- 学号：112404150212
- 班级：软件工程1242班
- 课程：大数据采集与处理
- 指导教师：李芬芬
- 实验内容：反爬检测原理与未隐身基线（bot.sannysoft.com）、playwright-stealth 2.x 隐身配置与前后对比、浏览器指纹与请求头伪装（UA / 视口屏幕 / 语言 / 时区 / 请求头 / 原型层 webdriver）、随机延时与人类行为模拟及综合隐身实践

## 一、实验目标

1. 理解常见反爬检测手段：`navigator.webdriver` 属性检测、浏览器指纹检测（Canvas、WebGL、AudioContext）、User-Agent 一致性检测、鼠标行为与输入模式分析、请求频率检测；
2. 访问 `https://bot.sannysoft.com/` 获取未隐身基线，能读懂主检测表（11 项）与指纹扫描表（20 项）的通过/失败含义；
3. 掌握 playwright-stealth 2.x 的正确用法：`Stealth(...).use_sync(sync_playwright())` 包裹整个上下文管理器，并对比隐身前后检测结果差异；
4. 掌握手动指纹伪装方法：`new_context(user_agent=..., locale=..., viewport=..., screen=..., timezone_id=..., extra_http_headers=...)` 与 `add_init_script` 在 `Navigator.prototype` 原型层覆盖 `webdriver`；
5. 掌握随机延时与模拟人类行为（随机等待、分步鼠标移动、随机滚动、逐字符输入），并综合 stealth、随机延时与指纹伪装访问检测站、提取数据保存为 CSV。

## 二、实验环境

| 项目 | 内容 |
| --- | --- |
| 操作系统 | Windows 11 |
| 开发语言 | Python 3.10.8（`C:\Users\shihen\AppData\Local\Programs\Python\Python310\python.exe`） |
| 依赖包 | playwright 1.66.1、playwright-stealth 2.0.3（`Stealth` 类）、random / time（标准库）、Pillow 12.2.0；`requirements.txt`：playwright>=1.66.0、playwright-stealth>=2.0.3、Pillow>=10.0.0 |
| 浏览器内核 | Chromium 161.0.8219.4，安装目录 `D:\ms-playwright`；有头模式 `headless=False` 运行，WebGL 使用本机 NVIDIA GeForce RTX 5060 Laptop GPU |
| 编辑器 | PyCharm 2026.2.3（`lab11/` 工程）+ 命令行 C 盘 Python 3.10.8 |
| 测试站点 | `https://bot.sannysoft.com/`（检测页，境外站点，导航超时设 90 秒）、`https://quotes.toscrape.com/`、百度首页 |
| 输出位置 | `lab11/output/`（5 个 CSV 与运行日志）、`lab11/images/`（17 张截图） |

## 三、实验步骤

| 步骤 | 内容 | 产出 |
| --- | --- | --- |
| 1 | 阅读实践11 指导书，梳理反爬检测维度与四项任务要求 | 需求清单 |
| 2 | 在 `lab11/` 下搭建工程：`config.py` 集中管理检测站地址、统一指纹参数（UA、视口/屏幕、语言、时区、请求头）与超时；`browser_utils.py` 封装 `parse_bot_tables()`、`bot_info()`、`bot_session()`、`save_csv()`；4 个任务脚本 + `main.py` + `make_shots.py` | 项目骨架 |
| 3 | 安装 `playwright-stealth 2.0.3` 到 C 盘 Python 3.10，确认 2.x 仅导出 `Stealth` 类 | 依赖就绪 |
| 4 | 任务1：有头模式访问 bot.sannysoft.com，读取 `navigator.webdriver` 等指纹字段，解析主检测表 11 项与指纹扫描表 20 项，保存基线 | `output/task1_baseline.csv`、截图 01~02 |
| 5 | 任务2：`Stealth(navigator_languages_override=("zh-CN","zh")).use_sync(sync_playwright())` 重新访问检测页，与基线对比 | `output/task2_compare.csv`、截图 03~06 |
| 6 | 任务3：手动上下文指纹 + 请求头 + `INIT_SCRIPT` 原型层覆盖 `webdriver`，做 10 项一致性自检 | `output/task3_fingerprint.csv`、截图 07~09 |
| 7 | 任务4：实现随机延时、鼠标分步移动、随机滚动、逐字符输入；组合 Stealth（`webgl_vendor=False, chrome_runtime=True`）+ 手动指纹 + 行为模拟访问检测页，并提取 quotes.toscrape.com 10 条名言 | `output/task4_detection.csv`、`task4_quotes.csv`、截图 10~15 |
| 8 | `main.py` 一键运行 4 个任务，`make_shots.py` 由真实源码/日志/CSV 渲染报告截图 | `output/run_all.txt`、截图 16~17 |
| 9 | 整理 README / REPORT 与 Word 报告，检查 git 状态并提交推送 | 报告文档 + Git 提交 |

## 四、验收标准与结果

| 任务 | 应达到的结果 | 实际结果 |
| --- | --- | --- |
| 1 反爬检测原理与基线 | 访问检测页并说明未隐身特征 | `navigator.webdriver=True`；主检测表 11 项：**10 通过 / 1 失败**（`WebDriver (New) -> present (failed)` 标红）；指纹扫描 20 项：**20 通过 / 0 失败** |
| 2 playwright-stealth 配置 | 正确应用 2.x 隐身并对比前后差异 | `Stealth(2.0.3).use_sync(sync_playwright())` 包裹后：`webdriver` True→**False**，主检测表 11/0（**11 项全通过**），指纹扫描 20/0，判定由未通过→通过；`navigator.languages` 由 `zh-CN` 变为 `zh-CN/zh` |
| 3 指纹与请求头伪装 | 修改 UA、请求头、视口/屏幕、原型层禁用 webdriver | 10 项一致性检查 **10/10 通过**：`webdriver=False`、`hasOwnProperty('webdriver')=False`、UA `Chrome/161.0.0.0`、`navigator.language=zh-CN`、languages 含 zh-CN、screen/viewport 1920×1080、请求头 `Accept-Language: zh-CN`、`Referer: https://www.baidu.com/`、主检测 WebDriver 项 `missing (passed)`；检测页主表 11/0、扫描 20/0 |
| 4 随机延时与综合实践 | 人类行为模拟 + 综合隐身通过检测并提取数据 | 综合配置（`webgl_vendor=False, chrome_runtime=True` + 手动指纹 + 有头）主检测表 **11 通过 / 0 失败**、指纹扫描 **20 通过 / 0 失败**，WebGL 保留真实 NVIDIA 显卡；提取 quotes 名言 **10 条**；`human_type` 逐字符输入「大数据采集」成功（约 148 ms/字符），综合流程耗时 17.7 s |

## 五、结果摘要

### 1. 隐身前后对比（`output/task2_compare.csv`）

| 阶段 | navigator.webdriver | hasOwnProperty | languages | 主检测通过/失败 | 指纹扫描通过/失败 | 判定 |
| --- | --- | --- | --- | --- | --- | --- |
| 未隐身基线 | True | False | zh-CN | 10 / 1 | 20 / 0 | 未通过 |
| Stealth 隐身 | **False** | False | zh-CN/zh | **11 / 0** | 20 / 0 | **通过** |

### 2. 手动指纹 10 项一致性检查（`output/task3_fingerprint.csv`）

| 检查项 | 期望值 | 实际值 | 结果 |
| --- | --- | --- | --- |
| navigator.webdriver | False | False | 通过 |
| hasOwnProperty('webdriver') | False | False | 通过 |
| User-Agent | Chrome/161.0.0.0 | 与配置一致 | 通过 |
| navigator.language | zh-CN | zh-CN | 通过 |
| navigator.languages 含 zh-CN | 含 zh-CN | zh-CN | 通过 |
| screen 分辨率 | 1920×1080 | 1920×1080 | 通过 |
| viewport 视口 | 1920×1080 | 1920×1080 | 通过 |
| 请求头 Accept-Language | 含 zh-CN | zh-CN | 通过 |
| 请求头 Referer | https://www.baidu.com/ | https://www.baidu.com/ | 通过 |
| 主检测表 WebDriver 项 | missing (passed) | missing (passed) | 通过 |

### 3. 综合隐身结果（`output/task4_detection.csv`、`task4_quotes.csv`）

- 检测页：`navigator.webdriver=False`，`hasOwnProperty('webdriver')=False`，`languages=['zh-CN','zh']`，视口/屏幕 1920×1080，主检测表 11/0、指纹扫描 20/0，WebGL 为真实 NVIDIA 显卡；
- 行为模拟：加载后随机延时 1.90 s；鼠标移动到 (345, 228) 分 16 步；向下滚动 215 px、263 px；百度首页 `human_type` 逐字符输入「大数据采集」，间隔约 148 ms；
- 数据提取：quotes.toscrape.com 提取首页 10 条名言（名言、作者、标签 4 列）。

## 六、项目结构

```text
lab11/
├── config.py                     检测站/名言站地址、USER_AGENT、视口/屏幕、语言、时区、请求头、超时
├── browser_utils.py              日志落盘、parse_bot_tables()、bot_info()、bot_session()、save_csv()
├── task1_baseline.py             任务1：未隐身基线访问 bot.sannysoft.com
├── task2_stealth.py              任务2：playwright-stealth 2.x 隐身前后对比
├── task3_fingerprint.py          任务3：手动指纹 + 请求头 + 原型层 webdriver 覆盖
├── task4_human_behavior.py       任务4：随机延时/人类行为 + 综合隐身 + 数据提取
├── main.py                       一键运行入口：依次执行任务1~4
├── make_shots.py                 由真实源码/日志/CSV 渲染报告截图
├── requirements.txt              playwright>=1.66.0、playwright-stealth>=2.0.3、Pillow>=10.0.0
├── output/
│   ├── task1_baseline.csv        未隐身基线检测明细（32 行 = 11 主表 + 20 扫描 + 表头）
│   ├── task2_compare.csv         隐身前后对比（2 行）
│   ├── task3_fingerprint.csv     手动指纹 10 项一致性检查
│   ├── task4_detection.csv       综合隐身检测明细
│   ├── task4_quotes.csv          名言 10 条 × 4 列
│   └── run_task1.txt ~ run_task4.txt、run_all.txt、run_summary.txt  运行日志
├── images/                       17 张截图（01~17，见下表）
├── README.md                     本文件
├── REPORT.md                     实验报告（Markdown 版）
└── 实验报告-11-洪英杰-112404150212.docx  实验报告（Word 版，已插入截图）
```

## 七、运行方式

```bash
# 1. 安装依赖（本次实验使用 C 盘 Python 3.10.8）
python -m pip install -r lab11/requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 2. 确认 Chromium 内核已存在于 D:\ms-playwright（lab07 已下载，可跳过）
#    config.py 会自动设置 PLAYWRIGHT_BROWSERS_PATH

# 3. 一键运行全部任务（约 1~2 分钟；检测页为境外站点，网络较慢时请耐心等待）
cd lab11
python main.py

# 也可单独运行某个任务
python task1_baseline.py
python task2_stealth.py
python task3_fingerprint.py
python task4_human_behavior.py

# 4. 重新生成报告截图（需先运行 main.py）
python make_shots.py
```

PyCharm：`Open` 选择 `lab11` 目录，解释器为 C 盘 Python 3.10.8，直接运行 `main.py` 即可复现。
说明：`task1_baseline.py`、`task2_stealth.py`、`task4_human_behavior.py` 会短暂弹出浏览器窗口（有头模式），用于获得真实的 WebGL/GPU 与插件特征。

## 八、截图清单（`images/`）

> 所有截图统一保存在 `images/`，文件名前缀与报告章节一一对应；`02`、`05`、`09`、`12`、`15` 为 Playwright 真实浏览器截图，其余为真实终端日志、源码、CSV 或检测表渲染。

| 文件 | 内容 | 对应报告 |
| --- | --- | --- |
| `01_task1_result.png` | 任务1 未隐身基线运行输出（webdriver=True 与检测表统计） | 图1 |
| `02_task1_bot_baseline.png` | 任务1 未隐身时检测页（WebDriver 一行标红 failed） | 图2 |
| `03_task2_code.png` | 任务2 核心代码 `probe_stealth()`：`Stealth().use_sync()` 包裹 `sync_playwright()` | 图3 |
| `04_task2_result.png` | 任务2 隐身前后运行输出对比 | 图4 |
| `05_task2_bot_stealth.png` | 任务2 Stealth 隐身后的检测页（11 项全部通过） | 图5 |
| `06_task2_compare_table.png` | 任务2 隐身前后检测结果对比表（由 CSV 渲染） | 图6 |
| `07_task3_code.png` | 任务3 指纹上下文参数与原型层 webdriver 覆盖代码 | 图7 |
| `08_task3_result.png` | 任务3 指纹伪装运行输出与 10 项一致性检查 | 图8 |
| `09_task3_bot_fingerprint.png` | 任务3 手动指纹伪装后的检测页（全部通过） | 图9 |
| `10_task4_code.png` | 任务4 核心代码：行为模拟函数与 `combined_session()` | 图10 |
| `11_task4_result.png` | 任务4 综合隐身、延时、数据提取与逐字符输入运行输出 | 图11 |
| `12_task4_bot_combined.png` | 任务4 综合隐身配置下的检测页（WebGL 为真实 NVIDIA） | 图12 |
| `13_task4_detection_table.png` | 任务4 综合检测结果明细（主检测表 11 项全部通过） | 图13 |
| `14_task4_quotes_table.png` | 任务4 综合配置下提取的 10 条名言数据 | 图14 |
| `15_task4_quotes_page.png` | 任务4 quotes.toscrape.com 真实页面截图 | 图15 |
| `16_output_files.png` | `output/` 结果文件清单 | 图16 |
| `17_main_all.png` | `main.py` 一键运行汇总 | 图17 |

## 九、合规说明

- 本实验仅用于课程学习，理解反爬检测维度与浏览器指纹一致性原理，不用于绕过真实商业网站的风控或安全措施；
- 检测页 `bot.sannysoft.com` 为公开的教学检测页，quotes.toscrape.com 为公开练习站，百度首页仅用于演示 `human_type` 输入，不采集用户数据；
- 每个任务顺序执行、有头模式单实例运行，并配合随机延时，未进行并发或高频请求；日志与 CSV 中不含账号、密码等敏感信息。
