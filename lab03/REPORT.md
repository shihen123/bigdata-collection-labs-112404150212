# 实验3 MySQL 数据存储1 实验报告

- 姓名：洪英杰
- 学号：112404150212
- 班级：软件工程1242班
- 课程：大数据采集与处理
- 案例1：5.3 节 豆瓣图书爬取 <http://www.bspider.top/doubanbook/>（P106）
- 案例2：5.4 节 安居客二手房信息爬取 <http://www.bspider.top/anjuke/>（P113）

## 一、实验目的与要求

1. 理解数据存储概念及执行流程；
2. 熟练使用 PyMySQL 库中的常用方法；
3. 安装 MySQL 与 PyMySQL 并调试；参考教材 7.2 创建数据库 `spider`、表 `info`，使用 Python 连接数据库后向表中新增数据；
4. 案例1 豆瓣图书爬取数据存入数据库；案例2 安居客二手房信息爬取数据存入数据库。

## 二、实验平台与环境

| 项目 | 内容 |
| --- | --- |
| 开发语言 | Python 3.10.8（C 盘已有 `C:\Users\shihen\AppData\Local\Programs\Python\Python310\python.exe`） |
| 数据库 | MySQL 8.0.45，Windows 服务 `MySQL80`（Running / Automatic），端口 3306 |
| 依赖库 | PyMySQL 1.2.4、requests 2.33.1、beautifulsoup4 4.14.3、lxml 6.0.4 |
| 编辑器 | PyCharm 2026.2.3 |
| 字符集 | 数据库/表 `utf8mb4`，连接 `charset='utf8mb4'` |

## 三、实验内容与完成情况

### 1. MySQL 软件安装成功

`mysql --version` 输出 `Ver 8.0.45 for Win64 on x86_64 (MySQL Community Server - GPL)`，Windows 服务 `MySQL80` 状态 `Running`、启动类型 `Automatic`；`check_db.py` 通过 PyMySQL 连接成功并读取到 MySQL 8.0.45 版本与现有数据库列表。

![图1 MySQL 安装与连接验证](images/01_mysql_installed.png)

### 2. PyMySQL 库成功

`pip show pymysql` 显示 `Name: PyMySQL / Version: 1.2.4`，在 C 盘 Python 3.10 中执行 `import pymysql` 成功，`pymysql.VERSION = (1, 2, 4, 'final')`。

![图2 PyMySQL 安装验证](images/02_pymysql_installed.png)

### 3. 教材 7.2：创建数据库 spider、表 info 并由 Python 新增数据

`demo_7_2_info.py` 先连接不指定数据库的 MySQL 实例执行 `CREATE DATABASE IF NOT EXISTS spider`，再连接 `spider` 库创建表：

```sql
CREATE TABLE IF NOT EXISTS info (
    id   INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    age  INT NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

随后使用 PyMySQL `cursor.executemany("INSERT INTO info (name, age) VALUES (%s, %s)", ...)` 新增 4 条数据（张三 20、李四 22、王五 19、赵六 21），`commit()` 后用 `SELECT id, name, age FROM info ORDER BY id` 查询验证；MySQL 命令行查看 `spider` 库包含 `bookinfo`、`houseinfo`、`info` 三张表。

![图3 Python + PyMySQL 建库建表并新增 info 表数据](images/03_info_demo_run.png)

![图4 MySQL 命令行查看 spider 库表与 info 记录](images/04_mysql_info_query.png)

### 4. 案例1 豆瓣图书爬取（5.3 节 P106）

**目标与数据要求**：请求 `http://www.bspider.top/doubanbook/`（《新书速递》），按“虚构类 / 非虚构类”两组列表解析每本图书的书名 `bookname`、评分 `score`、作者 `author`、出版社 `press`、出版时间 `pubdate`、分类 `category`、详情链接 `link`，封装后存入 `spider.bookinfo` 表。

**站点验证与解析**：浏览器 UA 下 HTTP 200（约 55 KB，标题“新书速递”），页面为 2 个 `ul.cover-col-4` 列表（`div.article` 虚构类 20 本、`div.aside` 非虚构类 20 本），共 40 本，无分页；字段位于 `.detail-frame h2 a`、`p.rating .font-small`、`p.color-gray`（按 ` / ` 拆分为作者 / 出版社 / 出版时间）。站点经代理偶发慢响应（首次请求约 43 s），采用 `timeout=60`、3 次重试与 `Session.trust_env=False` 后稳定返回。核心代码：

```python
def parse_gray(gray_text):
    parts = [p.strip() for p in _norm(gray_text).split(" / ") if p.strip()]
    if len(parts) >= 3:
        return " / ".join(parts[:-2]), parts[-2], parts[-1]
    ...

def parse_books(html):
    soup = BeautifulSoup(html, "lxml")
    for ul in soup.select("ul.cover-col-4"):
        h2 = ul.find_previous("h2")
        category = _norm(h2.get_text(" ", strip=True)).split("·")[0].strip()
        for li in ul.select(":scope > li"):
            title_a = li.select_one(".detail-frame h2 a")
            score_el = li.select_one("p.rating .font-small")
            gray_el = li.select_one("p.color-gray")
            ...
```

**运行与入库结果**：`case1_douban_books.py` 解析虚构类 20 本 + 非虚构类 20 本，共 40 本（其中 8 本页面评分为空或显示“评价人数不足”，`score` 字段保留原值/空串），`TRUNCATE bookinfo` 后 `executemany()` 批量写入 40 条并 `commit()`，校验 `bookinfo` 记录数 40（虚构类 20、非虚构类 20）；MySQL 命令行查询前 8 条与总数 40 正常。

![图5 案例1 豆瓣图书爬取运行与入库输出](images/05_douban_run.png)

![图6 MySQL 命令行查询 bookinfo 表](images/06_douban_db_query.png)

### 5. 案例2 安居客二手房信息爬取（5.4 节 P113）

**目标与数据要求**：请求 `http://www.bspider.top/anjuke/`，解析重庆二手房列表的卖点 `title`、楼盘/小区 `community`、地址 `address`、户型 `layout`、面积 `area`、朝向 `direction`、楼层 `floor_level`、建造年代 `build_year`、总价 `total_price`、单价 `unit_price`、房源链接 `link`，存入 `spider.houseinfo` 表。

**站点验证与反爬处理**：默认 requests UA 访问返回“访问验证 / 系统检测到您正在使用网页抓取工具访问安居客网站”提示页；改用 Chrome 浏览器 `User-Agent` 后 HTTP 200（约 280 KB），每页 60 个 `div.property` 房源卡片。分页“下一页”为 `?page=N`（页面只渲染 1~9，实测第 10 页仍有效，之后 next 为 `#`），因此跟随 `a.next` 抓取 10 页；10 页共 600 条中存在跨页重复，按房源详情链接去重后为 519 条不重复房源。

**核心代码**：

```python
def parse_page(html, page_no):
    soup = BeautifulSoup(html, "lxml")
    for card in soup.select("div.property"):
        title_el = card.select_one("h3.property-content-title-name")
        infos = card.select("div.property-content-info")
        layout = infos[0].select_one("p.property-content-info-attribute").get_text("", strip=True)
        extras = [p.get_text(" ", strip=True) for p in infos[0].select("p.property-content-info-text")]
        for text in extras:          # 无 label，按内容归类
            if "㎡" in text: area = text
            elif "年" in text and "建" in text: build_year = text
            elif "层" in text: floor_level = text
            elif any(k in text for k in ("东", "南", "西", "北")): direction = text
        ...
```

**运行与入库结果**：`case2_anjuke_houses.py` 逐页输出 `[第 N 页] HTTP 200，解析 60 条，去重后新增 … 条`，汇总共抓取 519 条不重复房源、各字段空值数为 0；`executemany()` 写入 `houseinfo` 519 条并 `commit()`，校验记录数 519，MySQL 命令行查询前 6 条与总数 519 正常。

![图7 案例2 安居客二手房爬取运行与入库输出](images/07_anjuke_run.png)

![图8 MySQL 命令行查询 houseinfo 表](images/08_anjuke_db_query.png)

### 6. PyCharm 项目打开与运行

`lab03` 目录可直接在 PyCharm 中 `File → Open` 打开（首次选择“信任项目”），解释器为 C 盘 Python 3.10.8；已配置 `main (all)`、`demo_7_2_info`、`case1_douban`、`case2_anjuke` 四个运行配置。

![图9 PyCharm 打开 lab03 项目](images/09_pycharm_project.png)

![图10 PyCharm 中查看案例2 爬虫源码](images/10_pycharm_code.png)

## 四、遇到的问题和解决方法

1. **安居客反爬验证页**：默认 requests/爬虫 UA 访问返回“系统检测到您正在使用网页抓取工具访问安居客网站”。解决方法：请求头使用完整 Chrome 浏览器 `User-Agent`（`config.HEADERS`），并加入“访问验证/抓取工具”关键字检测，命中则重试报错。
2. **站点慢响应与代理超时**：豆瓣图书首次请求耗时约 43 s，本机代理偶发 `Read timed out`。解决方法：`REQUEST_TIMEOUT=60`、`MAX_RETRIES=3` 重试；`requests.Session().trust_env=False` 直连目标站；关闭连接复用后稳定返回 200。
3. **安居客分页只显示 1~9**：底部 `a.next` 指向 `?page=N`，第 9 页 next 为 `?page=10`、第 10 页 next 为 `#`，第 11 页起回落到末页数据。解决方法：从 `a.next@href` 解析下一页，遇到 `#` 或缺少 `page=` 停止，最多 10 页，避免重复抓取。
4. **跨页重复房源**：10 页各 60 条共解析 600 条，但相邻页存在重叠，直接入库会有重复记录。解决方法：以详情链接（去掉查询参数）作为唯一键在内存中去重，最终 519 条不重复房源写入数据库。
5. **字段无 label / 多值拆分**：豆瓣 `p.color-gray` 由 ` / ` 分隔且可能包含多位作者/绘者，按 ` / ` 拆分后取最后两段为出版社与出版时间，其余合并为作者；评分为空或“评价人数不足”时 `score` 用 `VARCHAR(20)` 保留原值。安居客房屋信息多个 `p.property-content-info-text` 无字段名，按“㎡ / 年建造 / 层 / 朝向”特征归类。
6. **幂等与事务**：重复运行脚本时数据会重复追加，因此在建表后 `TRUNCATE TABLE` 清空并重置自增 id，再 `executemany()` 批量写入并 `commit()`；异常时 `rollback()`，`finally` 中关闭连接。
7. **数据库账号与编码**：MySQL root 密码写入 `config.py` 默认值并允许环境变量 `LAB3_DB_PASSWORD` 覆盖，脚本和截图不打印密码；数据库/表使用 `utf8mb4`，CSV/控制台输出避免中文乱码。

## 五、未解决的问题

无未解决的技术问题。补充说明：豆瓣《新书速递》页面本身无分页（40 本），故案例1 以该栏目全部图书为采集范围；安居客 10 页共 600 条中有 81 条跨页重复，按链接去重后入库 519 条不重复房源。

## 六、本次实验用到的重要知识点或代码

**问题1：利用 PyMySQL 将数据存储到 MySQL 中，大致分四个步骤，分别是哪些步骤？**

1. **创建数据库连接对象**：`conn = pymysql.connect(host="127.0.0.1", port=3306, user="root", password="******", database="spider", charset="utf8mb4")`；
2. **获取游标对象**：`cur = conn.cursor()`（可指定 `DictCursor` 返回字典）；
3. **执行 SQL 语句**：`cur.execute(sql, params)` 或 `cur.executemany(sql, rows)`，使用 `%s` 占位符参数化，防止 SQL 注入；
4. **提交事务并关闭资源**：`conn.commit()`（异常时 `conn.rollback()`），然后 `cur.close()`、`conn.close()`。

**问题2：豆瓣读书-新书速递页面数据结构观察与存储思路？**

真实页面（`https://book.douban.com/latest?subcat=全部`，教学镜像为 `http://www.bspider.top/doubanbook/`）按“虚构类/非虚构类”分组展示图书，每组为一个 `ul.cover-col-4`，每个 `li` 内含图书封面链接、`h2 a` 书名与详情链接、`p.rating` 评分、`p.color-gray` 作者/出版社/出版时间（以 ` / ` 分隔）以及 `p.detail` 简介。存储思路：

1. 设计 `bookinfo` 表：`id` 自增主键 + `bookname`、`score`、`author`、`press`、`pubdate`、`category`、`link`（可选 `intro`），评分与出版时间允许为空/原值（“评价人数不足”）；
2. `requests` 获取 HTML → `BeautifulSoup`/`lxml` 按 `ul.cover-col-4 > li` 解析并用 ` / ` 拆分作者/出版社/日期；
3. `PyMySQL` 用 `executemany()` 批量插入，`commit()` 提交，失败 `rollback()`；
4. 以详情链接（或豆瓣 subject id）建立唯一索引，后续可用 `INSERT ... ON DUPLICATE KEY UPDATE` 增量更新去重；多作者/译者场景可拆出 `author` 表与图书-作者关联表满足范式。
