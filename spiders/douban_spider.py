import os
import re
import time
import logging
from typing import List, Dict, Any, Optional, Tuple
from playwright.sync_api import sync_playwright, Page, Browser, BrowserContext

from config.settings import config
from utils.logger import logger
from utils.downloader import download_image
from utils.helpers import (
    clean_text, parse_duration, parse_rating, extract_year, 
    extract_imdb_id, split_and_clean, sleep_with_random_delay
)
from database.db_manager import db_manager
from proxy.proxy_manager import proxy_manager


class DoubanSpider:
    """
    豆瓣Top250电影爬虫
    """
    
    def __init__(self):
        """初始化爬虫"""
        self.start_url = config.spider.START_URL
        self.total_pages = config.spider.TOTAL_PAGES
        self.crawl_interval = config.spider.CRAWL_INTERVAL
        self.random_interval = config.spider.RANDOM_INTERVAL_RANGE
        self.page_timeout = config.spider.PAGE_TIMEOUT
        self.max_retries = config.spider.MAX_RETRIES
        
        self.browser = None
        self.context = None
        self.page = None
        
        self.crawled_count = 0
        self.failed_count = 0
        
        logger.info("Douban spider initialized")
    
    def __enter__(self):
        """进入上下文管理器，初始化浏览器"""
        self._init_browser()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """退出上下文管理器，关闭浏览器"""
        self._close_browser()
    
    def _init_browser(self):
        """初始化Playwright浏览器"""
        try:
            playwright = sync_playwright().start()
            
            # 获取代理
            proxy = proxy_manager.get_proxy()
            
            # 浏览器启动选项
            browser_options = {
                "headless": config.spider.BROWSER_HEADLESS,
                "slow_mo": config.spider.BROWSER_SLOW_MO,
            }
            
            # 如果有代理，添加代理配置
            if proxy:
                browser_options["proxy"] = {
                    "server": proxy
                }
                logger.info(f"Using proxy: {proxy}")
            
            # 启动浏览器
            self.browser = playwright.chromium.launch(**browser_options)
            
            # 创建上下文
            self.context = self.browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                viewport={"width": 1920, "height": 1080},
            )
            
            # 创建页面
            self.page = self.context.new_page()
            self.page.set_default_timeout(self.page_timeout * 1000)
            
            logger.info("Browser initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize browser: {e}")
            raise
    
    def _close_browser(self):
        """关闭浏览器"""
        try:
            if self.page:
                self.page.close()
                self.page = None
            
            if self.context:
                self.context.close()
                self.context = None
            
            if self.browser:
                self.browser.close()
                self.browser = None
            
            logger.info("Browser closed successfully")
        except Exception as e:
            logger.error(f"Failed to close browser: {e}")
    
    def crawl(self) -> Tuple[int, int]:
        """
        开始爬取豆瓣Top250电影
        
        Returns:
            (成功爬取数量, 失败数量)
        """
        logger.info(f"Starting to crawl Douban Top250, total pages: {self.total_pages}")
        
        try:
            for page_num in range(self.total_pages):
                start = page_num * 25
                page_url = f"{self.start_url}?start={start}&filter="
                
                logger.info(f"Crawling page {page_num + 1}/{self.total_pages}: {page_url}")
                
                # 爬取当前页面
                success = self._crawl_page(page_url)
                if not success:
                    logger.error(f"Failed to crawl page {page_num + 1}")
                    self.failed_count += 1
                    continue
                
                # 随机延迟，避免被封
                sleep_with_random_delay(*self.random_interval)
            
            logger.info(f"Crawling completed. Success: {self.crawled_count}, Failed: {self.failed_count}")
            return self.crawled_count, self.failed_count
            
        except Exception as e:
            logger.error(f"Unexpected error during crawling: {e}")
            self.failed_count += 1
            return self.crawled_count, self.failed_count
    
    def _crawl_page(self, page_url: str) -> bool:
        """
        爬取单个页面
        
        Args:
            page_url: 页面URL
            
        Returns:
            是否爬取成功
        """
        for retry in range(self.max_retries):
            try:
                # 导航到页面
                self.page.goto(page_url)
                
                # 等待页面加载完成
                self.page.wait_for_selector(".grid_view")
                
                # 模拟滚动，加载更多内容
                self._simulate_scroll()
                
                # 获取电影列表
                movie_items = self.page.query_selector_all(".grid_view .item")
                logger.info(f"Found {len(movie_items)} movies on page")
                
                # 遍历电影项
                for movie_item in movie_items:
                    try:
                        # 获取电影详情URL
                        detail_url = movie_item.query_selector(".hd a").get_attribute("href")
                        if not detail_url:
                            logger.warning("No detail URL found")
                            continue
                        
                        # 爬取电影详情
                        self._crawl_movie_detail(detail_url)
                        
                        # 随机延迟
                        sleep_with_random_delay(*self.random_interval)
                        
                    except Exception as e:
                        logger.error(f"Failed to process movie item: {e}")
                        self.failed_count += 1
                        continue
                
                return True
                
            except Exception as e:
                logger.warning(f"Failed to crawl page {page_url} (Attempt {retry + 1}/{self.max_retries}): {e}")
                
                if retry == self.max_retries - 1:
                    logger.error(f"All retries failed for page: {page_url}")
                    return False
                
                # 重试延迟
                time.sleep(2 ** retry)
        
        return False
    
    def _crawl_movie_detail(self, detail_url: str) -> bool:
        """
        爬取电影详情
        
        Args:
            detail_url: 电影详情页URL
            
        Returns:
            是否爬取成功
        """
        for retry in range(self.max_retries):
            try:
                # 导航到详情页
                self.page.goto(detail_url)
                
                # 等待页面加载完成
                self.page.wait_for_selector(".title")
                
                # 模拟滚动
                self._simulate_scroll()
                
                # 解析电影数据
                movie_data = self._parse_movie_detail()
                
                # 下载海报图片
                poster_path = download_image(
                    movie_data.get("poster_url"),
                    movie_data["ranking"],
                    movie_data["title"]
                )
                movie_data["poster_path"] = poster_path
                
                # 解析评论
                reviews = self._parse_reviews()
                
                # 保存到数据库
                self._save_movie_data(movie_data, reviews)
                
                self.crawled_count += 1
                logger.info(f"Successfully crawled movie: {movie_data['title']} (Rank: {movie_data['ranking']})")
                
                return True
                
            except Exception as e:
                logger.warning(f"Failed to crawl movie detail {detail_url} (Attempt {retry + 1}/{self.max_retries}): {e}")
                
                if retry == self.max_retries - 1:
                    logger.error(f"All retries failed for movie: {detail_url}")
                    self.failed_count += 1
                    return False
                
                # 重试延迟
                time.sleep(2 ** retry)
        
        return False
    
    def _parse_movie_detail(self) -> Dict[str, Any]:
        """
        解析电影详情页数据
        
        Returns:
            电影数据字典
        """
        movie_data = {}
        
        # 获取排名
        ranking_text = self.page.query_selector(".top250-no")
        if ranking_text:
            ranking = int(ranking_text.text_content().replace("No.", ""))
        else:
            # 从URL中提取排名
            ranking_match = re.search(r"subject/(\d+)", self.page.url)
            ranking = ranking_match.group(1) if ranking_match else 0
        movie_data["ranking"] = ranking
        
        # 获取标题
        title = self.page.query_selector(".title:nth-child(1)")
        movie_data["title"] = clean_text(title.text_content()) if title else ""
        
        # 获取原始标题
        original_title = self.page.query_selector(".original-title")
        movie_data["original_title"] = clean_text(original_title.text_content()) if original_title else ""
        
        # 获取评分
        rating = self.page.query_selector(".rating_num")
        movie_data["rating"] = parse_rating(rating.text_content()) if rating else 0.0
        
        # 获取基本信息
        info_text = self.page.query_selector(".related-info .indent .pl + span")
        if info_text:
            info = info_text.text_content()
            movie_data.update(self._parse_info_text(info))
        
        # 获取剧情简介
        description = self.page.query_selector(".related-info .all")
        if not description:
            description = self.page.query_selector(".related-info .indent span:nth-child(2)")
        if description:
            movie_data["description"] = clean_text(description.text_content())
        else:
            movie_data["description"] = ""
        
        # 获取海报URL
        poster = self.page.query_selector(".nbgnbg img")
        movie_data["poster_url"] = poster.get_attribute("src") if poster else ""
        
        return movie_data
    
    def _parse_info_text(self, info_text: str) -> Dict[str, Any]:
        """
        解析基本信息文本
        
        Args:
            info_text: 基本信息文本
            
        Returns:
            解析后的信息字典
        """
        info_dict = {
            "directors": "",
            "writers": "",
            "actors": "",
            "genre": "",
            "country": "",
            "language": "",
            "release_date": "",
            "duration": 0,
            "又名": "",
            "imdb_id": ""
        }
        
        # 分割信息行
        lines = info_text.split("\n")
        
        for line in lines:
            line = clean_text(line)
            if not line:
                continue
            
            if line.startswith("导演:"):
                info_dict["directors"] = clean_text(line.replace("导演:", ""))
            elif line.startswith("编剧:"):
                info_dict["writers"] = clean_text(line.replace("编剧:", ""))
            elif line.startswith("主演:"):
                info_dict["actors"] = clean_text(line.replace("主演:", ""))
            elif line.startswith("类型:"):
                info_dict["genre"] = clean_text(line.replace("类型:", ""))
            elif line.startswith("制片国家/地区:"):
                info_dict["country"] = clean_text(line.replace("制片国家/地区:", ""))
            elif line.startswith("语言:"):
                info_dict["language"] = clean_text(line.replace("语言:", ""))
            elif line.startswith("上映日期:"):
                info_dict["release_date"] = clean_text(line.replace("上映日期:", ""))
            elif line.startswith("片长:"):
                duration_str = clean_text(line.replace("片长:", ""))
                info_dict["duration"] = parse_duration(duration_str) or 0
            elif line.startswith("又名:"):
                info_dict["又名"] = clean_text(line.replace("又名:", ""))
            elif line.startswith("IMDb:"):
                imdb_str = clean_text(line.replace("IMDb:", ""))
                info_dict["imdb_id"] = extract_imdb_id(imdb_str)
        
        return info_dict
    
    def _parse_reviews(self) -> List[Dict[str, Any]]:
        """
        解析电影评论
        
        Returns:
            评论列表
        """
        reviews = []
        
        try:
            # 查找评论区
            review_items = self.page.query_selector_all(".comment-item")
            
            # 只获取前N条评论
            max_reviews = config.review.TOP_REVIEWS_COUNT
            
            for i, item in enumerate(review_items[:max_reviews]):
                review = {}
                
                # 获取评论者
                reviewer = item.query_selector(".comment-info a")
                review["reviewer"] = clean_text(reviewer.text_content()) if reviewer else ""
                
                # 获取评论内容
                content = item.query_selector(".comment-content")
                if content:
                    review["content"] = clean_text(content.text_content())
                else:
                    continue
                
                # 获取评分
                rating = item.query_selector(".rating")
                if rating:
                    rating_class = rating.get_attribute("class")
                    rating_match = re.search(r"allstar(\d+)0", rating_class)
                    if rating_match:
                        review["rating"] = int(rating_match.group(1)) * 2
                
                # 获取评论日期
                comment_date = item.query_selector(".comment-time")
                review["comment_date"] = clean_text(comment_date.text_content()) if comment_date else ""
                
                reviews.append(review)
            
        except Exception as e:
            logger.error(f"Failed to parse reviews: {e}")
        
        return reviews
    
    def _save_movie_data(self, movie_data: Dict[str, Any], reviews: List[Dict[str, Any]]):
        """
        保存电影数据到数据库
        
        Args:
            movie_data: 电影数据字典
            reviews: 评论列表
        """
        try:
            # 插入或更新电影数据
            movie_id = db_manager.insert_movie(movie_data)
            
            # 插入评论
            if reviews:
                db_manager.insert_reviews(movie_id, reviews)
            
        except Exception as e:
            logger.error(f"Failed to save movie data: {e}")
            raise
    
    def _simulate_scroll(self):
        """
        模拟滚动，加载更多内容"""
        try:
            # 滚动到底部
            self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            time.sleep(0.5)
            
            # 滚动到顶部
            self.page.evaluate("window.scrollTo(0, 0)")
            time.sleep(0.3)
            
            # 滚动到中间
            self.page.evaluate("window.scrollTo(0, document.body.scrollHeight / 2)")
            time.sleep(0.2)
            
        except Exception as e:
            logger.warning(f"Failed to simulate scroll: {e}")
    
    def resume_crawl(self, start_ranking: int = 1):
        """
        恢复爬取
        
        Args:
            start_ranking: 开始爬取的排名
        """
        logger.info(f"Resuming crawl from ranking {start_ranking}")
        
        # 计算起始页面
        start_page = (start_ranking - 1) // 25
        
        # 从起始页面开始爬取
        for page_num in range(start_page, self.total_pages):
            start = page_num * 25
            page_url = f"{self.start_url}?start={start}&filter="
            
            logger.info(f"Resuming crawl page {page_num + 1}/{self.total_pages}: {page_url}")
            
            # 爬取当前页面
            success = self._crawl_page(page_url)
            if not success:
                logger.error(f"Failed to crawl page {page_num + 1}")
                self.failed_count += 1
                continue
            
            # 随机延迟
            sleep_with_random_delay(*self.random_interval)


# 创建全局爬虫实例
douban_spider = DoubanSpider()
