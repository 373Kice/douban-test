import re
import random
import time
from typing import List, Dict, Any, Optional
from datetime import datetime


def clean_text(text: str) -> str:
    """
    清理文本，去除多余的空格、换行符等
    
    Args:
        text: 原始文本
        
    Returns:
        清理后的文本
    """
    if not text:
        return ""
    
    # 去除首尾空格
    text = text.strip()
    
    # 替换连续的换行符和空格为单个空格
    text = re.sub(r'\s+', ' ', text)
    
    # 去除特殊字符（根据需要调整）
    text = re.sub(r'[\u200b-\u200f\u2028-\u202f]', '', text)
    
    return text


def format_datetime(dt: datetime = None, format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    格式化日期时间
    
    Args:
        dt: 日期时间对象，默认为当前时间
        format_str: 格式化字符串
        
    Returns:
        格式化后的日期时间字符串
    """
    if dt is None:
        dt = datetime.now()
    
    return dt.strftime(format_str)


def generate_random_delay(min_delay: int, max_delay: int) -> float:
    """
    生成随机延迟时间
    
    Args:
        min_delay: 最小延迟（秒）
        max_delay: 最大延迟（秒）
        
    Returns:
        随机延迟时间（秒）
    """
    return random.uniform(min_delay, max_delay)


def parse_duration(duration_str: str) -> Optional[int]:
    """
    解析片长字符串，转换为分钟
    
    Args:
        duration_str: 片长字符串，如 "142分钟" 或 "2小时22分钟"
        
    Returns:
        转换后的分钟数，失败返回None
    """
    if not duration_str:
        return None
    
    # 提取数字
    numbers = list(map(int, re.findall(r'\d+', duration_str)))
    
    if not numbers:
        return None
    
    # 处理不同格式
    if "小时" in duration_str or "h" in duration_str.lower():
        if len(numbers) == 2:
            # 2小时22分钟 -> 2*60 + 22 = 142
            return numbers[0] * 60 + numbers[1]
        elif len(numbers) == 1:
            # 2小时 -> 2*60 = 120
            return numbers[0] * 60
    
    # 默认认为是分钟
    return numbers[0]


def extract_year(release_date: str) -> Optional[int]:
    """
    从上映日期中提取年份
    
    Args:
        release_date: 上映日期字符串，如 "1994-09-23(美国)"
        
    Returns:
        提取的年份，失败返回None
    """
    if not release_date:
        return None
    
    # 提取4位数字年份
    match = re.search(r'\d{4}', release_date)
    if match:
        return int(match.group())
    
    return None


def parse_rating(rating_str: str) -> Optional[float]:
    """
    解析评分字符串，转换为浮点数
    
    Args:
        rating_str: 评分字符串，如 "9.7"
        
    Returns:
        转换后的评分，失败返回None
    """
    if not rating_str:
        return None
    
    try:
        return float(rating_str)
    except ValueError:
        return None


def extract_imdb_id(imdb_str: str) -> Optional[str]:
    """
    从IMDb字符串中提取IMDb ID
    
    Args:
        imdb_str: IMDb字符串，如 "tt0111161"
        
    Returns:
        提取的IMDb ID，失败返回None
    """
    if not imdb_str:
        return None
    
    # 匹配IMDb ID格式：tt followed by 7-8 digits
    match = re.search(r'tt\d{7,8}', imdb_str)
    if match:
        return match.group()
    
    return None


def split_and_clean(text: str, separator: str = "/") -> List[str]:
    """
    分割字符串并清理每个部分
    
    Args:
        text: 原始字符串
        separator: 分隔符
        
    Returns:
        分割并清理后的字符串列表
    """
    if not text:
        return []
    
    parts = text.split(separator)
    cleaned_parts = [clean_text(part) for part in parts if clean_text(part)]
    
    return cleaned_parts


def safe_get(d: Dict[str, Any], path: str, default: Any = None) -> Any:
    """
    安全获取嵌套字典中的值
    
    Args:
        d: 字典对象
        path: 路径，如 "a.b.c"
        default: 默认值
        
    Returns:
        获取到的值或默认值
    """
    keys = path.split(".")
    result = d
    
    for key in keys:
        if isinstance(result, dict) and key in result:
            result = result[key]
        else:
            return default
    
    return result


def sleep_with_random_delay(base_delay: int = 2, random_range: tuple = (1, 3)):
    """
    带有随机延迟的睡眠
    
    Args:
        base_delay: 基础延迟（秒）
        random_range: 随机延迟范围（秒）
    """
    delay = base_delay + generate_random_delay(*random_range)
    time.sleep(delay)


def format_number(num: int, pad_length: int = 0) -> str:
    """
    格式化数字，添加前导零
    
    Args:
        num: 数字
        pad_length: 填充长度
        
    Returns:
        格式化后的字符串
    """
    return f"{num:0{pad_length}d}"
