import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 项目根目录
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 爬虫配置
class SpiderConfig:
    # 豆瓣Top250首页URL
    START_URL = "https://movie.douban.com/top250"
    
    # 总页数
    TOTAL_PAGES = 10
    
    # 每页电影数量
    MOVIES_PER_PAGE = 25
    
    # 爬取间隔（秒）
    CRAWL_INTERVAL = 2
    
    # 随机爬取间隔范围（秒）
    RANDOM_INTERVAL_RANGE = (1, 3)
    
    # 页面加载超时时间（秒）
    PAGE_TIMEOUT = 30
    
    # 浏览器配置
    BROWSER_HEADLESS = True
    BROWSER_SLOW_MO = 50  # 模拟人类操作的延迟（毫秒）
    
    # 最大重试次数
    MAX_RETRIES = 3

# 数据库配置
class DatabaseConfig:
    # SQLite数据库路径
    DB_PATH = os.path.join(BASE_DIR, "database", "douban_top250.db")
    
    # 连接超时时间（秒）
    CONNECT_TIMEOUT = 10
    
    # 批量插入数量
    BATCH_INSERT_SIZE = 10

# 图片下载配置
class ImageConfig:
    # 图片存储目录
    SAVE_DIR = os.path.join(BASE_DIR, "images")
    
    # 图片下载超时时间（秒）
    DOWNLOAD_TIMEOUT = 15
    
    # 图片最大重试次数
    MAX_RETRIES = 3
    
    # 图片命名格式：{ranking}_{title}.jpg
    NAMING_FORMAT = "{ranking}_{title}"

# 日志配置
class LogConfig:
    # 日志级别
    LOG_LEVEL = "INFO"
    
    # 日志文件路径
    LOG_FILE = os.path.join(BASE_DIR, "logs", "douban_spider.log")
    
    # 日志文件大小限制（MB）
    LOG_FILE_SIZE = 10
    
    # 日志文件备份数量
    LOG_BACKUP_COUNT = 5

# 代理配置
class ProxyConfig:
    # 是否启用代理
    ENABLED = False
    
    # 代理列表（预留接口）
    PROXY_LIST = []
    
    # 代理轮换间隔（秒）
    ROTATE_INTERVAL = 300

# 评论配置
class ReviewConfig:
    # 每个电影爬取的评论数量
    TOP_REVIEWS_COUNT = 5

# 导出配置
class ExportConfig:
    # 是否导出为CSV
    EXPORT_CSV = False
    
    # CSV文件路径
    CSV_PATH = os.path.join(BASE_DIR, "exports", "douban_top250.csv")

# 合并所有配置
class Config:
    spider = SpiderConfig()
    database = DatabaseConfig()
    image = ImageConfig()
    log = LogConfig()
    proxy = ProxyConfig()
    review = ReviewConfig()
    export = ExportConfig()

# 创建全局配置实例
config = Config()
