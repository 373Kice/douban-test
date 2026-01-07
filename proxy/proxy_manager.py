import random
import logging
import time
from typing import List, Optional, Dict, Any

from config.settings import config

logger = logging.getLogger(__name__)


class ProxyManager:
    """
    代理管理器，负责代理的管理和轮换
    """
    
    def __init__(self):
        """初始化代理管理器"""
        self.proxies = config.proxy.PROXY_LIST.copy()
        self.current_proxy = None
        self.rotate_interval = config.proxy.ROTATE_INTERVAL
        self.last_rotate_time = time.time()
        self.enabled = config.proxy.ENABLED
        
        logger.info(f"Proxy manager initialized, enabled: {self.enabled}, proxies: {len(self.proxies)}")
    
    def add_proxy(self, proxy: str) -> None:
        """
        添加代理
        
        Args:
            proxy: 代理字符串，格式为 "http://ip:port" 或 "https://ip:port"
        """
        if proxy not in self.proxies:
            self.proxies.append(proxy)
            logger.debug(f"Added proxy: {proxy}")
    
    def remove_proxy(self, proxy: str) -> None:
        """
        移除代理
        
        Args:
            proxy: 要移除的代理字符串
        """
        if proxy in self.proxies:
            self.proxies.remove(proxy)
            logger.debug(f"Removed proxy: {proxy}")
    
    def get_proxy(self) -> Optional[str]:
        """
        获取一个代理
        
        Returns:
            代理字符串，没有代理或未启用代理时返回None
        """
        if not self.enabled or not self.proxies:
            return None
        
        # 检查是否需要轮换代理
        self._check_rotate()
        
        # 如果当前没有代理或代理列表已变更，随机选择一个
        if not self.current_proxy or self.current_proxy not in self.proxies:
            self.current_proxy = random.choice(self.proxies)
            logger.debug(f"Selected new proxy: {self.current_proxy}")
        
        return self.current_proxy
    
    def get_random_proxy(self) -> Optional[str]:
        """
        随机获取一个代理
        
        Returns:
            随机选择的代理字符串，没有代理或未启用代理时返回None
        """
        if not self.enabled or not self.proxies:
            return None
        
        proxy = random.choice(self.proxies)
        logger.debug(f"Randomly selected proxy: {proxy}")
        return proxy
    
    def _check_rotate(self) -> None:
        """
        检查是否需要轮换代理
        """
        current_time = time.time()
        if current_time - self.last_rotate_time >= self.rotate_interval:
            self.current_proxy = None
            self.last_rotate_time = current_time
            logger.debug("Proxy rotated due to time interval")
    
    def load_proxies_from_file(self, file_path: str) -> int:
        """
        从文件加载代理列表
        
        Args:
            file_path: 代理文件路径，每行一个代理
            
        Returns:
            加载的代理数量
        """
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                proxies = [line.strip() for line in f if line.strip()]
            
            self.proxies = proxies
            logger.info(f"Loaded {len(proxies)} proxies from file: {file_path}")
            return len(proxies)
        except Exception as e:
            logger.error(f"Failed to load proxies from file {file_path}: {e}")
            return 0
    
    def clear_proxies(self) -> None:
        """
        清空代理列表
        """
        self.proxies.clear()
        self.current_proxy = None
        logger.info("Proxy list cleared")
    
    def get_proxy_count(self) -> int:
        """
        获取代理数量
        
        Returns:
            代理数量
        """
        return len(self.proxies)
    
    def test_proxy(self, proxy: str, test_url: str = "https://www.baidu.com") -> bool:
        """
        测试代理是否可用
        
        Args:
            proxy: 要测试的代理
            test_url: 测试URL，默认为百度
            
        Returns:
            代理是否可用
        """
        import requests
        
        proxies = {
            "http": proxy,
            "https": proxy
        }
        
        try:
            response = requests.get(
                test_url,
                proxies=proxies,
                timeout=5
            )
            if response.status_code == 200:
                logger.debug(f"Proxy {proxy} is working")
                return True
            else:
                logger.debug(f"Proxy {proxy} returned status code: {response.status_code}")
                return False
        except Exception as e:
            logger.debug(f"Proxy {proxy} test failed: {e}")
            return False
    
    def filter_working_proxies(self, test_url: str = "https://www.baidu.com") -> List[str]:
        """
        筛选可用的代理
        
        Args:
            test_url: 测试URL
            
        Returns:
            可用的代理列表
        """
        working_proxies = []
        
        for proxy in self.proxies:
            if self.test_proxy(proxy, test_url):
                working_proxies.append(proxy)
        
        logger.info(f"Filtered {len(working_proxies)} working proxies from {len(self.proxies)} total proxies")
        return working_proxies


# 创建全局代理管理器实例
proxy_manager = ProxyManager()
