import logging
import os
from logging.handlers import RotatingFileHandler


def setup_logger(logger_name: str = __name__, log_level: int = logging.INFO) -> logging.Logger:
    """
    设置日志配置
    
    Args:
        logger_name: 日志名称
        log_level: 日志级别
        
    Returns:
        配置好的logger实例
    """
    # 创建logger
    logger = logging.getLogger(logger_name)
    logger.setLevel(log_level)
    logger.propagate = False
    
    # 检查是否已有处理器，避免重复添加
    if not logger.handlers:
        # 日志格式
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(log_level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        # 确保logs目录存在
        log_dir = 'logs'
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # 文件处理器
        file_handler = RotatingFileHandler(
            os.path.join(log_dir, 'douban_spider.log'),
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5
        )
        file_handler.setLevel(log_level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


# 创建默认logger实例
logger = setup_logger()
