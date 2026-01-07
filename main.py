import argparse
import logging
import sys
from datetime import datetime

from spiders.douban_spider import DoubanSpider
from utils.logger import setup_logger
from database.db_manager import db_manager
from config.settings import config

# 设置日志
logger = setup_logger("main", logging.INFO)


def main():
    """
    项目主入口函数
    """
    try:
        # 解析命令行参数
        args = parse_arguments()
        
        # 根据参数调整日志级别
        if args.debug:
            logger.setLevel(logging.DEBUG)
            logger.debug("Debug mode enabled")
        
        # 打印启动信息
        print_start_info()
        
        # 执行爬取任务
        if args.command == "crawl":
            run_crawl(args)
        
        # 执行统计任务
        elif args.command == "stats":
            show_stats()
        
        # 执行其他命令...
        
        else:
            logger.error(f"Unknown command: {args.command}")
            sys.exit(1)
            
    except KeyboardInterrupt:
        logger.info("Crawling interrupted by user")
        sys.exit(0)
    
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        sys.exit(1)


def parse_arguments():
    """
    解析命令行参数
    
    Returns:
        解析后的参数对象
    """
    parser = argparse.ArgumentParser(
        description="Douban Top250 Movie Crawler",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  python main.py crawl                # 启动爬取
  python main.py crawl --resume 50    # 从第50名开始爬取
  python main.py crawl --debug        # 调试模式
  python main.py stats                # 显示统计信息
"""
    )
    
    # 子命令
    subparsers = parser.add_subparsers(dest="command", required=True, help="Available commands")
    
    # crawl 命令
    crawl_parser = subparsers.add_parser("crawl", help="Start crawling Douban Top250")
    crawl_parser.add_argument(
        "--resume", 
        type=int, 
        default=1, 
        help="Resume crawling from specified ranking (default: 1)"
    )
    crawl_parser.add_argument(
        "--debug", 
        action="store_true", 
        help="Enable debug mode"
    )
    crawl_parser.add_argument(
        "--headless", 
        action="store_true", 
        default=True, 
        help="Run browser in headless mode (default: True)"
    )
    crawl_parser.add_argument(
        "--no-headless", 
        action="store_false", 
        dest="headless", 
        help="Run browser in non-headless mode"
    )
    
    # stats 命令
    stats_parser = subparsers.add_parser("stats", help="Show crawling statistics")
    
    return parser.parse_args()


def print_start_info():
    """
    打印启动信息
    """
    print("=" * 60)
    print("  Douban Top250 Movie Crawler")
    print(f"  Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Version: 1.0.0")
    print("=" * 60)
    print()


def run_crawl(args):
    """
    执行爬取任务
    
    Args:
        args: 命令行参数
    """
    # 创建爬虫实例
    with DoubanSpider() as spider:
        # 根据参数执行爬取
        if args.resume > 1:
            logger.info(f"Resuming crawl from ranking {args.resume}")
            spider.resume_crawl(args.resume)
        else:
            logger.info("Starting full crawl of Douban Top250")
            success_count, failed_count = spider.crawl()
            
            # 打印爬取结果
            print()
            print("=" * 60)
            print("  Crawling Summary")
            print("=" * 60)
            print(f"  Total Movies: 250")
            print(f"  Success: {success_count}")
            print(f"  Failed: {failed_count}")
            print(f"  Completion Rate: {success_count / 250 * 100:.1f}%")
            print(f"  End Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print("=" * 60)


def show_stats():
    """
    显示统计信息
    """
    # 获取数据库中的电影数量
    movie_count = db_manager.get_movie_count()
    
    # 打印统计信息
    print()
    print("=" * 60)
    print("  Crawling Statistics")
    print("=" * 60)
    print(f"  Total Movies in Database: {movie_count}")
    print(f"  Progress: {movie_count / 250 * 100:.1f}%")
    print(f"  Remaining: {250 - movie_count}")
    print("=" * 60)
    print()


if __name__ == "__main__":
    main()
