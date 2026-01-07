import os
import requests
import logging
import time
from typing import Optional
from urllib.parse import urlparse, unquote

from config.settings import config

logger = logging.getLogger(__name__)


def download_image(
    url: str,
    ranking: int,
    title: str,
    save_dir: str = None,
    timeout: int = None,
    max_retries: int = None
) -> Optional[str]:
    """
    下载图片并保存到本地
    
    Args:
        url: 图片URL
        ranking: 电影排名
        title: 电影标题
        save_dir: 保存目录，默认为配置中的目录
        timeout: 下载超时时间，默认为配置中的时间
        max_retries: 最大重试次数，默认为配置中的次数
        
    Returns:
        保存的图片路径，失败返回None
    """
    if not url:
        logger.warning("No image URL provided")
        return None
    
    # 使用默认配置
    save_dir = save_dir or config.image.SAVE_DIR
    timeout = timeout or config.image.DOWNLOAD_TIMEOUT
    max_retries = max_retries or config.image.MAX_RETRIES
    
    # 确保保存目录存在
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)
        logger.info(f"Created image save directory: {save_dir}")
    
    # 生成图片文件名
    filename = _generate_filename(ranking, title, url)
    save_path = os.path.join(save_dir, filename)
    
    # 检查文件是否已存在
    if os.path.exists(save_path):
        logger.debug(f"Image already exists: {save_path}")
        return save_path
    
    # 下载图片
    for retry in range(max_retries):
        try:
            logger.debug(f"Downloading image: {url} (Attempt {retry + 1}/{max_retries})")
            
            # 发送请求
            response = requests.get(
                url,
                timeout=timeout,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                    "Referer": "https://movie.douban.com/"
                },
                stream=True
            )
            response.raise_for_status()
            
            # 保存图片
            with open(save_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            logger.info(f"Successfully downloaded image: {save_path}")
            return save_path
        
        except requests.RequestException as e:
            logger.warning(f"Failed to download image {url} (Attempt {retry + 1}/{max_retries}): {e}")
            
            # 最后一次重试失败，返回None
            if retry == max_retries - 1:
                logger.error(f"All retries failed for image: {url}")
                return None
            
            # 重试间隔（指数退避）
            retry_delay = 2 ** retry
            logger.debug(f"Retrying in {retry_delay} seconds...")
            time.sleep(retry_delay)
        
        except Exception as e:
            logger.error(f"Unexpected error while downloading image {url}: {e}")
            return None
    
    return None


def _generate_filename(ranking: int, title: str, url: str) -> str:
    """
    生成图片文件名
    
    Args:
        ranking: 电影排名
        title: 电影标题
        url: 图片URL
        
    Returns:
        生成的文件名
    """
    # 获取文件扩展名
    parsed_url = urlparse(url)
    path = parsed_url.path
    extension = os.path.splitext(unquote(path))[1]
    
    # 如果没有扩展名，默认使用jpg
    if not extension:
        extension = ".jpg"
    
    # 清理标题中的特殊字符
    cleaned_title = _clean_filename(title)
    
    # 生成文件名：{ranking}_{title}{extension}
    filename = f"{ranking:03d}_{cleaned_title}{extension}"
    
    return filename


def _clean_filename(filename: str) -> str:
    """
    清理文件名中的特殊字符
    
    Args:
        filename: 原始文件名
        
    Returns:
        清理后的文件名
    """
    # 替换特殊字符
    invalid_chars = '<>:/\\|?*"'
    for char in invalid_chars:
        filename = filename.replace(char, "_")
    
    # 替换空格为下划线
    filename = filename.replace(" ", "_")
    
    # 移除多余的下划线
    filename = "_".join([part for part in filename.split("_") if part])
    
    # 限制文件名长度
    max_length = 100
    if len(filename) > max_length:
        filename = filename[:max_length]
    
    return filename


def get_image_path(ranking: int, title: str, url: str, save_dir: str = None) -> str:
    """
    获取图片保存路径（不下载）
    
    Args:
        ranking: 电影排名
        title: 电影标题
        url: 图片URL
        save_dir: 保存目录，默认为配置中的目录
        
    Returns:
        图片保存路径
    """
    save_dir = save_dir or config.image.SAVE_DIR
    filename = _generate_filename(ranking, title, url)
    return os.path.join(save_dir, filename)
