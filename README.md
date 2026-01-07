# 豆瓣Top250电影爬虫

一个基于Python Playwright框架的豆瓣电影Top250数据爬取项目，支持完整的数据爬取、图片下载和SQLite数据库存储。

## 技术栈

- **Python 3.8+**
- **Playwright** - 现代浏览器自动化框架
- **SQLite** - 轻量级数据库
- **Logging** - Python标准日志库
- **Pytest** - 单元测试框架

## 项目结构

```
├── config/               # 配置文件目录
│   ├── __init__.py
│   └── settings.py       # 项目配置
├── database/             # 数据库目录
│   ├── __init__.py
│   ├── db_manager.py     # 数据库管理
│   ├── douban_top250.db  # SQLite数据库文件
│   └── schema.sql        # 数据库初始化脚本
├── images/               # 图片存储目录
├── logs/                 # 日志文件目录
├── proxy/                # 代理配置目录
│   ├── __init__.py
│   └── proxy_manager.py  # 代理管理
├── spiders/              # 爬虫脚本目录
│   ├── __init__.py
│   └── douban_spider.py  # 豆瓣爬虫核心逻辑
├── tests/                # 测试目录
│   ├── __init__.py
│   ├── test_database.py  # 数据库测试
│   ├── test_helpers.py   # 辅助函数测试
│   └── test_spider.py    # 爬虫测试
├── utils/                # 工具函数目录
│   ├── __init__.py
│   ├── downloader.py     # 图片下载工具
│   ├── helpers.py        # 通用辅助函数
│   └── logger.py         # 日志配置
├── main.py               # 项目主入口
├── requirements.txt      # 项目依赖
└── README.md             # 项目说明文档
```

## 安装和配置

### 1. 克隆项目

```bash
git clone <repository-url>
cd 豆瓣爬虫
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 安装Playwright浏览器

```bash
playwright install
```

## 使用方法

### 基本用法

#### 启动完整爬取

```bash
python main.py crawl
```

#### 从指定排名恢复爬取

```bash
python main.py crawl --resume 50
```

#### 调试模式

```bash
python main.py crawl --debug
```

#### 显示统计信息

```bash
python main.py stats
```

### 命令行参数

```
Douban Top250 Movie Crawler

positional arguments:
  {crawl,stats}         Available commands

optional arguments:
  -h, --help            show this help message and exit

crawl:
  --resume RESUME       Resume crawling from specified ranking (default: 1)
  --debug               Enable debug mode
  --headless            Run browser in headless mode (default: True)
  --no-headless         Run browser in non-headless mode

stats:
  --help                show this help message and exit
```

## 功能说明

### 爬取功能

- ✅ 自动爬取豆瓣Top250所有10页电影数据
- ✅ 支持从任意排名恢复爬取
- ✅ 模拟真实浏览器行为，绕过反爬虫机制
- ✅ 随机延迟，避免被封IP
- ✅ 完整的错误处理和重试机制

### 数据收集

爬取的电影数据包括：

- **排名** - 电影在Top250中的排名
- **电影名称** - 中文名称和原始名称
- **评分** - 豆瓣评分
- **导演** - 导演信息
- **编剧** - 编剧信息
- **主演** - 主要演员
- **类型** - 电影类型
- **制片国家/地区** - 制作国家或地区
- **语言** - 电影语言
- **上映日期** - 上映时间
- **片长** - 电影时长（分钟）
- **又名** - 电影的其他名称
- **IMDb ID** - IMDb标识符
- **剧情简介** - 电影简介
- **海报** - 海报图片URL和本地路径
- **热门评论** - Top5用户评论

### 图片下载

- ✅ 自动下载电影海报图片
- ✅ 本地存储，支持多种图片格式
- ✅ 图片命名规范：`{ranking:03d}_{title}.jpg`
- ✅ 下载失败自动重试

### 数据库功能

- ✅ SQLite数据库存储
- ✅ 自动去重，避免重复数据
- ✅ 完整的数据表结构
- ✅ 支持数据更新
- ✅ 高效的批量插入

## 配置选项

### 主要配置文件

所有配置项都位于 `config/settings.py` 文件中，主要配置包括：

#### 爬虫配置
- `START_URL` - 爬取起始URL
- `TOTAL_PAGES` - 总页数
- `CRAWL_INTERVAL` - 爬取间隔（秒）
- `RANDOM_INTERVAL_RANGE` - 随机延迟范围（秒）
- `BROWSER_HEADLESS` - 是否无头模式

#### 数据库配置
- `DB_PATH` - 数据库文件路径
- `BATCH_INSERT_SIZE` - 批量插入大小

#### 图片配置
- `SAVE_DIR` - 图片保存目录
- `DOWNLOAD_TIMEOUT` - 下载超时时间

## 日志管理

- ✅ 多级日志：DEBUG, INFO, WARNING, ERROR
- ✅ 日志文件滚动
- ✅ 控制台和文件双输出
- ✅ 详细的日志格式：时间戳、模块、级别、消息

### 日志文件

日志文件位于 `logs/` 目录下，文件名为 `douban_spider.log`

## 注意事项

1. **反爬虫机制**：豆瓣网站有反爬虫机制，建议：
   - 不要频繁运行爬虫
   - 适当调整爬取间隔
   - 考虑使用代理（预留接口）

2. **浏览器设置**：
   - 默认使用无头模式，如需查看浏览器行为，使用 `--no-headless` 参数
   - 浏览器会自动下载所需的驱动

3. **存储空间**：
   - 完整爬取会下载约250张海报图片，占用约100-200MB存储空间
   - 数据库文件约1-2MB

4. **网络环境**：
   - 确保网络连接稳定
   - 如需使用代理，可在配置文件中启用

## 测试

### 运行所有测试

```bash
pytest
```

### 运行特定测试

```bash
# 运行数据库测试
pytest tests/test_database.py -v

# 运行爬虫测试
pytest tests/test_spider.py -v
```

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！

## 问题反馈

如有任何问题或建议，请提交Issue或联系开发者。

---

**更新日期**：2026-01-07
**版本**：1.0.0
