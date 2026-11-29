# 实验4 动态网页爬取 —— 实验报告

- 姓名：洪英杰
- 学号：112404150212
- 班级：软件工程1242班

---

## 一、实验目的与要求

**目的**

1. 理解动态网页的爬取流程；
2. 熟练使用 Selenium 自动化（基于 Edge 浏览器）的常用方法。

**要求**（任选其中之二）

1. 自动打开百度首页，自动输入关键词，自动运行检索，给出检索结果；
2. 利用 Selenium 模拟鼠标翻页操作爬取软科中国排名网页 <https://www.shanghairanking.cn/rankings/bcur/2025>；
3. 登陆自己喜欢的网站，爬取任意信息并存储。

本实验完成了要求（1）与要求（2）。

## 二、实验平台与环境

1. 开发语言：Python 3.10.8
2. 调用的包：
   - selenium 4.54.0：包含 webdriver、Service、ActionChains、By，驱动 Edge 浏览器实现自动化网页访问、页面滚动、模拟点击翻页；
   - time：获取本地时间，统计程序开始、结束运行时刻，实现页面等待延时。
3. 调试和运行环境：
   - 本地 PC，Windows 操作系统；
   - 编辑器：PyCharm，解释器为 C 盘 Python（`C:\Users\shihen\AppData\Local\Programs\Python\Python310\python.exe`）；
   - Python 环境已安装 selenium 第三方库；
   - Edge 浏览器 158.0.4370.45，配套 msedgedriver 驱动位于 `D:/msedgedriver64/msedgedriver.exe`；
   - 网络正常，能访问百度与软科排名网页。

## 三、实验内容与完成情况

### 案例1 百度检索自动化

流程：打开百度首页 → 定位搜索框 → 逐字输入关键词 → 回车提交 → 显式等待结果 → 解析标题与链接 → 截图 → 写 CSV。

代码见 `case1_baidu_search.py`，关键点：

```python
box = wait_visible(driver, (By.ID, "chat-textarea"))
for ch in keyword:              # 逐字输入，模拟人工键入
    box.send_keys(ch)
box.send_keys(Keys.ENTER)       # 回车提交检索
```

百度首页已改版，传统 `input#kw` 被隐藏，改用当前可见的 `textarea#chat-textarea`。

结果：解析到 8 条结果（已按 `baidu.php` 跳转特征过滤掉推广链接），写入 `output/baidu_results.csv`。

### 案例2 软科排名模拟鼠标翻页爬取

软科排名页由 Vue 在浏览器端渲染，`requests` 只能拿到空骨架，必须用 Selenium。
每页 30 条、共 20 页，用 `ActionChains` 模拟鼠标点击「下一页」逐页抓取：

```python
driver.execute_script("window.scrollTo(0, document.body.scrollHeight)")
ActionChains(driver).move_to_element(nxt).pause(0.3).click().perform()
WebDriverWait(driver, 20).until(
    lambda d: d.find_element(By.CSS_SELECTOR, ".ant-pagination-item-active").text.strip() == str(page + 1))
```

结果：20 页共 **589 所**高校（与页面「共 589 所学校」一致），写入 `output/shanghairanking.csv`，
字段为排名、学校名称、英文名称、办学标签、省市、类型、总分、办学层次。

### 证据截图（images/）

| 文件 | 内容 |
| --- | --- |
| 01_code_selenium.png | 驱动创建 + 自动检索的代码 |
| 02_baidu_result.png | 百度检索结果页 |
| 03_code_parser.png | 两个案例的数据解析代码 |
| 04_rank_page1.png | 软科排名首页 |
| 05_code_save.png | 数据存储代码 |
| 06_rank_page20.png | 翻到第 20 页 |
| 07_csv_data.png | 存储到 CSV 的数据内容 |
| 08_code_paging.png | 模拟鼠标翻页的代码 |

## 四、遇到的问题和解决方法

1. **百度首页改版导致定位失败。** `input#kw` 还在 DOM 里但已隐藏（尺寸 0×0），`send_keys` 抛 `ElementNotInteractableException`。解决：改用可见的 `textarea#chat-textarea`，输入后按回车提交。
2. **检索时弹出「百度安全验证」。** 被识别出 webdriver 自动化特征。解决：`--disable-blink-features=AutomationControlled`、去掉 `enable-automation` 开关、CDP 注入脚本把 `navigator.webdriver` 置为 `undefined`，并改为有界面模式运行。
3. **selenium 安装失败、速度极慢。** 默认 PyPI 源下载 12 MB 安装包一直超时。解决：改用国内镜像 `pip install -i https://mirrors.aliyun.com/pypi/simple selenium`，18 秒完成。
4. **msedgedriver 版本不匹配。** 驱动必须与 Edge 主版本一致，否则报 `SessionNotCreatedException`。解决：下载 158.0.4370.45 同版本驱动放入 `D:/msedgedriver64/`。
5. **软科页面用 requests 拿不到数据。** 排名表格由 Vue 动态渲染。解决：Selenium 打开页面，显式等待 `table tbody tr` 至少 30 行后再解析。
6. **翻页后立刻解析会拿到上一页数据。** 表格异步刷新。解决：显式等待 `.ant-pagination-item-active` 的页码变成目标页；翻页前先滚动到底部，再用 `ActionChains` 移动鼠标并点击。

## 五、未解决的问题

无。

## 六、本次实验用到的重要知识点或代码

**问题1：根据 id 定位某个元素，用到的函数是什么？**

答：用 `By.ID`，写法是 `driver.find_element(By.ID, "chat-textarea")`，返回第一个 id 匹配的元素（取全部匹配用 `find_elements`）。旧版本 Selenium 的等价写法是 `driver.find_element_by_id("chat-textarea")`。本实验案例1 就是用 `By.ID` 定位百度首页的搜索框与提交按钮。

**问题2：爬虫过程中是否设置了等待，用的是哪种等待函数？**

答：设置了，共用了三种。

1. 隐式等待：`driver.implicitly_wait(10)`，对所有 `find_element` 全局生效；
2. 显式等待：`WebDriverWait(driver, 20).until(EC.visibility_of_element_located((By.ID, "chat-textarea")))` 等输入框可见，用 `wait_count` 等检索结果 / 排名表格出现；
3. 自定义条件的显式等待：翻页后等到 `.ant-pagination-item-active` 的页码变化，再解析，避免拿到旧数据。

此外用 `time.sleep()` 做少量固定延时，模拟人工操作节奏。

**核心代码（模拟鼠标翻页）**

```python
def click_next_page(driver, current_page: int) -> bool:
    nxt = driver.find_element(By.CSS_SELECTOR, ".ant-pagination-next")
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight)")
    time.sleep(0.6)
    if "ant-pagination-disabled" in (nxt.get_attribute("class") or ""):
        return False
    ActionChains(driver).move_to_element(nxt).pause(0.3).click().perform()
    WebDriverWait(driver, 20).until(
        lambda d: d.find_element(By.CSS_SELECTOR, ".ant-pagination-item-active")
        .text.strip() == str(current_page + 1)
    )
    return True
```
