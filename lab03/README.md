# 实验3 MySQL 数据存储1

- 姓名：洪英杰
- 学号：112404150212
- 班级：软件工程1242班
- 课程：大数据采集与处理
- 实验内容：教材 7.2（建库 `spider`、建表 `info`、Python 新增数据）；5.3 节 案例1 豆瓣图书爬取（P106）；5.4 节 案例2 安居客二手房信息爬取（P113）
- 目标站点：<http://www.bspider.top/doubanbook/>、<http://www.bspider.top/anjuke/>

## 一、实验目标

1. 理解数据存储概念及执行流程（采集 → 解析 → 入库 → 查询）；
2. 熟练使用 PyMySQL 库中的常用方法（`connect`、`cursor`、`execute`/`executemany`、`commit`/`rollback`、`close`）；
3. 安装并调试 MySQL 软件与 PyMySQL 库，使用 Python 连接 MySQL 完成建库、建表与新增数据；
4. 将豆瓣图书、安居客二手房两个爬虫的采集结果存入 MySQL 数据库。

## 二、实验步骤

| 步骤 | 内容 | 产出 |
| --- | --- | --- |
| 1 | 验证 MySQL 8.0.45 已安装且服务 `MySQL80` 运行中；在 C 盘 Python 3.10.8 中安装 PyMySQL 1.2.4 并导入测试 | `images/01`、`images/02` |
| 2 | 参考教材 7.2：创建数据库 `spider`（utf8mb4），创建表 `info(id, name, age)`，用 PyMySQL 连接后向 `info` 表新增 4 条数据并查询验证 | `demo_7_2_info.py`、`images/03`、`images/04` |
| 3 | 验证两个目标站点可访问、可爬取，记录反爬/性能限制与处理方案 | 见第五节、报告第四节 |
| 4 | 案例1：请求豆瓣《新书速递》，解析虚构类/非虚构类 2 组共 40 本图书的 7 个字段，批量写入 `bookinfo` 表 | `case1_douban_books.py`、`images/05`、`images/06` |
| 5 | 案例2：请求安居客重庆二手房，跟随分页抓取 10 页×60 条，解析 11 个字段、按详情链接去重后批量写入 `houseinfo` 表 | `case2_anjuke_houses.py`、`images/07`、`images/08` |
| 6 | PyCharm 打开 `lab03`（解释器 C 盘 Python 3.10.8 + 4 个运行配置），截图、写入报告并提交 GitHub | `images/09`、`images/10`、报告 |

## 三、数据要求与验收标准

| 要求 | 数据要求 / 实现要求 | 验收标准 | 实际结果 |
| --- | --- | --- | --- |
| MySQL 与 PyMySQL | 安装 MySQL、PyMySQL 并调试 | 能连接本地 MySQL，`SELECT VERSION()` 成功 | MySQL 8.0.45，MySQL80 服务 Running；PyMySQL 1.2.4 `import pymysql OK` |
| 教材 7.2 | 创建数据库 `spider`、表 `info`，Python 连接后新增数据 | `spider.info` 存在且含 Python 新增的记录 | `info(id, name, age)` 新增 4 条（张三/李四/王五/赵六），查询可见 |
| 案例1 豆瓣图书 | 爬取《新书速递》图书数据并存入数据库 | 书名、评分、作者、出版社、出版时间等字段解析正确、入库成功 | 虚构类 20 + 非虚构类 20 = **40 本**，`bookinfo` 40 条，7 个字段入库，0 条缺失书名/作者/出版社 |
| 案例2 安居客二手房 | 爬取重庆二手房信息并存入数据库 | 卖点、楼盘、地址、户型、面积、朝向、楼层、年代、总价、单价等入库成功 | 10 页共解析 600 条，按详情链接去重后 **519 条**不重复房源，`houseinfo` 519 条，各字段空值 0 |
| 规范 | 参数化 SQL、异常回滚、连接关闭；可重复运行；PyCharm 可打开运行 | 代码注释清晰、凭据可通过环境变量覆盖、`main.py` 一键运行 | 全部使用 `%s` 参数化与 `executemany`，`try/finally close`，`TRUNCATE`+批量写入保证幂等 |

## 四、数据库设计（数据库 `spider`，字符集 utf8mb4）

| 表 | 来源 | 字段 | 记录数 |
| --- | --- | --- | --- |
| `info` | 教材 7.2 PyMySQL 新增数据演示 | `id` 自增主键、`name` 姓名、`age` 年龄 | 4 |
| `bookinfo` | 案例1 豆瓣图书（新书速递） | `id`、`bookname` 书名、`score` 评分、`author` 作者、`press` 出版社、`pubdate` 出版时间、`category` 分类（虚构类/非虚构类）、`link` 详情链接 | 40 |
| `houseinfo` | 案例2 安居客重庆二手房 | `id`、`title` 卖点、`community` 楼盘/小区、`address` 地址、`layout` 户型、`area` 面积、`direction` 朝向、`floor_level` 楼层、`build_year` 建造年代、`total_price` 总价、`unit_price` 单价、`link` 房源链接 | 519 |

## 五、站点验证、访问限制与调整

| 站点 | 验证结果 | 限制 / 调整 |
| --- | --- | --- |
| 豆瓣图书 `http://www.bspider.top/doubanbook/` | 浏览器 UA 下 HTTP 200（约 55 KB，标题“新书速递”），页面为“虚构类/非虚构类”2 组 `ul.cover-col-4`，每组 20 本，共 40 本，无分页 | 经代理偶发慢响应（首次请求约 43 s）：`timeout=60` + 3 次重试 + `Session.trust_env=False` 绕过不稳定的本机代理 |
| 安居客 `http://www.bspider.top/anjuke/` | 默认 requests UA 返回“访问验证 / 系统检测到您正在使用网页抓取工具访问安居客网站”反爬页；改用浏览器 `User-Agent` 后 HTTP 200（约 280 KB），每页 60 条 `div.property` | ① 反爬 → `HEADERS` 使用 Chrome UA；② 分页“下一页”为 `?page=N`，页面只显示 1~9，实测 `?page=10` 有效、第 10 页后 next 为 `#` → 跟随 `a.next` 抓取 10 页；③ 10 页共解析 600 条存在跨页重复 → 按详情链接去重得 519 条；④ 字段无 label 的多个 `<p class="property-content-info-text">` 按内容特征（㎡/朝向/层/年建造）归类 |

## 六、项目结构

```text
lab03/
├── config.py                   数据库连接（可用环境变量覆盖）、目标 URL、浏览器请求头、超时/重试
├── db_utils.py                 PyMySQL 工具：get_connection / ensure_database / truncate_table / fetch_all / print_table
├── check_db.py                 数据库状态检查：MySQL 版本、已有数据库、spider 各表记录数
├── demo_7_2_info.py            教材 7.2：建库 spider、建表 info、PyMySQL 新增 4 条数据并查询
├── case1_douban_books.py       案例1：豆瓣图书《新书速递》爬取 → bookinfo（40 条）
├── case2_anjuke_houses.py      案例2：安居客重庆二手房翻页爬取 → houseinfo（519 条）
├── main.py                     一键运行入口：check / info / douban / anjuke
├── requirements.txt            pymysql、requests、beautifulsoup4、lxml
├── .idea/                      PyCharm 工程（C 盘 Python 3.10 解释器 + 4 个运行配置）
├── images/                     报告证据截图 01~10
├── README.md                   本文件
├── REPORT.md                   实验报告（Markdown 版）
└── 实验报告-3-洪英杰-112404150212.docx   实验报告（Word 版，已插入截图）
```

## 七、运行方法

```bash
# 0. 前置：MySQL 服务已启动（服务名 MySQL80），root 密码默认读取环境变量 LAB3_DB_PASSWORD（默认 123456）
# 1. 安装依赖（使用 C 盘已有 Python 3.10：C:\Users\shihen\AppData\Local\Programs\Python\Python310\python.exe）
python -m pip install -r requirements.txt

# 2. 进入项目目录
cd lab03

# 3. 方式 A：一键运行（状态检查 → 7.2 info 演示 → 案例1 豆瓣 → 案例2 安居客）
python main.py

# 4. 方式 B：分步运行
python check_db.py                # 检查 MySQL/PyMySQL 连接与数据表状态
python demo_7_2_info.py           # 教材 7.2：建库/建表/新增数据
python case1_douban_books.py      # 案例1：豆瓣图书 -> spider.bookinfo
python case2_anjuke_houses.py     # 案例2：安居客二手房 -> spider.houseinfo

# 5. 命令行核对数据库（mysql CLI）
#    USE spider; SHOW TABLES; SELECT * FROM info;
#    SELECT COUNT(*) FROM bookinfo;   -- 40
#    SELECT COUNT(*) FROM houseinfo;  -- 519
```

PyCharm：`File → Open` 选择 `lab03` 目录，解释器为
`C:\Users\shihen\AppData\Local\Programs\Python\Python310\python.exe`（Python 3.10.8），
运行配置提供 `main (all)`、`demo_7_2_info`、`case1_douban`、`case2_anjuke` 四项。

## 八、截图清单（`images/`）

| 文件 | 内容 |
| --- | --- |
| `01_mysql_installed.png` | MySQL 8.0.45 客户端版本、`MySQL80` 服务 Running、Python+PyMySQL 连接测试成功 |
| `02_pymysql_installed.png` | `pip show pymysql`（PyMySQL 1.2.4）与 Python 3.10 中 `import pymysql OK` |
| `03_info_demo_run.png` | 教材 7.2 脚本运行：建库 `spider`、建表 `info`、PyMySQL 新增 4 条并查询 |
| `04_mysql_info_query.png` | MySQL 命令行查看 `spider` 库表（bookinfo/houseinfo/info）与 `info` 表 4 条记录 |
| `05_douban_run.png` | 案例1 豆瓣图书爬取运行：HTTP 200、解析 2 组 40 本、入库 `bookinfo` 40 条及预览 |
| `06_douban_db_query.png` | MySQL 命令行查询 `bookinfo` 前 8 条与总数 40 |
| `07_anjuke_run.png` | 案例2 安居客运行：10 页逐页解析/去重、入库 `houseinfo` 519 条及预览 |
| `08_anjuke_db_query.png` | MySQL 命令行查询 `houseinfo` 前 6 条与总数 519 |
| `09_pycharm_project.png` | PyCharm 打开 `lab03` 项目界面（项目树、运行配置、Python 3.10.8） |
| `10_pycharm_code.png` | PyCharm 中查看 `case2_anjuke_houses.py` 的 `parse_page()` 源码 |

## 九、重要知识点：PyMySQL 存 MySQL 的四个步骤

1. **创建数据库连接对象**：`conn = pymysql.connect(host, port, user, password, database, charset='utf8mb4')`；
2. **获取游标对象**：`cur = conn.cursor()`；
3. **执行 SQL 语句**：`cur.execute(sql, params)` 或 `cur.executemany(sql, rows)`（参数化 `%s` 防注入）；
4. **提交事务并关闭资源**：`conn.commit()`（异常 `conn.rollback()`），最后 `cur.close()`、`conn.close()`。

豆瓣读书《新书速递》数据结构与存储思路：页面按“虚构类 / 非虚构类”分组（`div.article` / `div.aside` 下的 `ul.cover-col-4 > li`），
每本书含书名（`h2 a`）、评分（`p.rating .font-small`）、作者/出版社/出版日期（`p.color-gray`，以 ` / ` 分隔）、简介（`p.detail`）与详情链接；
可按“一本书一条记录”设计 `bookinfo` 表（`id、bookname、score、author、press、pubdate、category、link`，可选 `intro`），
用 requests 获取 HTML → BeautifulSoup/lxml 解析 → `executemany` 批量写入；多作者/译者可拆出 `author` 关联表，`link` 加唯一索引用于增量 `UPSERT` 去重。
