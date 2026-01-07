import os
import sys
import pytest
from datetime import datetime

# 将项目根目录添加到系统路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.helpers import (
    clean_text,
    format_datetime,
    generate_random_delay,
    parse_duration,
    extract_year,
    parse_rating,
    extract_imdb_id,
    split_and_clean,
    safe_get,
    sleep_with_random_delay,
    format_number
)


class TestHelpers:
    """辅助函数测试"""
    
    def test_clean_text(self):
        """测试文本清理功能"""
        # 测试基本清理
        assert clean_text("  测试文本  ") == "测试文本"
        
        # 测试多行文本清理
        assert clean_text("\n\n测试\n多行\n文本\n\n") == "测试 多行 文本"
        
        # 测试特殊字符清理
        assert clean_text("测试\u200b文本") == "测试文本"
        
        # 测试空文本
        assert clean_text("") == ""
        assert clean_text(None) == ""
    
    def test_format_datetime(self):
        """测试日期时间格式化功能"""
        # 测试默认格式
        dt = datetime(2023, 1, 1, 12, 0, 0)
        assert format_datetime(dt) == "2023-01-01 12:00:00"
        
        # 测试自定义格式
        assert format_datetime(dt, "%Y-%m-%d") == "2023-01-01"
        assert format_datetime(dt, "%H:%M:%S") == "12:00:00"
        
        # 测试当前时间
        now = datetime.now()
        formatted_now = format_datetime()
        assert formatted_now.startswith(str(now.year))
    
    def test_generate_random_delay(self):
        """测试随机延迟生成功能"""
        # 测试生成的延迟在指定范围内
        min_delay = 1
        max_delay = 3
        for _ in range(10):
            delay = generate_random_delay(min_delay, max_delay)
            assert min_delay <= delay <= max_delay
    
    def test_parse_duration(self):
        """测试片长解析功能"""
        # 测试分钟格式
        assert parse_duration("142分钟") == 142
        assert parse_duration("90分钟") == 90
        
        # 测试小时分钟格式
        assert parse_duration("2小时22分钟") == 142
        assert parse_duration("1小时30分钟") == 90
        
        # 测试小时格式
        assert parse_duration("2小时") == 120
        
        # 测试英文格式
        assert parse_duration("142 min") == 142
        assert parse_duration("2h 22min") == 142
        
        # 测试空值
        assert parse_duration("") is None
        assert parse_duration(None) is None
    
    def test_extract_year(self):
        """测试年份提取功能"""
        # 测试标准格式
        assert extract_year("1994-09-23(美国)") == 1994
        assert extract_year("2001-07-20") == 2001
        
        # 测试中文格式
        assert extract_year("1997年12月19日") == 1997
        
        # 测试复杂格式
        assert extract_year("1994(美国) / 1995(法国)") == 1994
        
        # 测试空值
        assert extract_year("") is None
        assert extract_year(None) is None
    
    def test_parse_rating(self):
        """测试评分解析功能"""
        # 测试正常评分
        assert parse_rating("9.7") == 9.7
        assert parse_rating("8.5") == 8.5
        
        # 测试整数评分
        assert parse_rating("9") == 9.0
        
        # 测试空值
        assert parse_rating("") is None
        assert parse_rating(None) is None
        
        # 测试无效值
        assert parse_rating("abc") is None
    
    def test_extract_imdb_id(self):
        """测试IMDb ID提取功能"""
        # 测试正常格式
        assert extract_imdb_id("tt0111161") == "tt0111161"
        assert extract_imdb_id("tt0468569") == "tt0468569"
        
        # 测试包含其他文本的格式
        assert extract_imdb_id("https://www.imdb.com/title/tt0111161/") == "tt0111161"
        assert extract_imdb_id("IMDb: tt0111161") == "tt0111161"
        
        # 测试空值
        assert extract_imdb_id("") is None
        assert extract_imdb_id(None) is None
        
        # 测试无效值
        assert extract_imdb_id("invalid") is None
    
    def test_split_and_clean(self):
        """测试字符串分割和清理功能"""
        # 测试基本分割
        assert split_and_clean("a/b/c") == ["a", "b", "c"]
        
        # 测试带有空格的分割
        assert split_and_clean("a  /  b  /  c") == ["a", "b", "c"]
        
        # 测试空值
        assert split_and_clean("") == []
        assert split_and_clean(None) == []
        
        # 测试自定义分隔符
        assert split_and_clean("a,b,c", ",") == ["a", "b", "c"]
        
        # 测试连续分隔符
        assert split_and_clean("a//b//c") == ["a", "b", "c"]
    
    def test_safe_get(self):
        """测试安全获取嵌套字典值功能"""
        # 测试数据
        test_dict = {
            "a": {
                "b": {
                    "c": 123
                },
                "d": "test"
            }
        }
        
        # 测试正常路径
        assert safe_get(test_dict, "a.b.c") == 123
        assert safe_get(test_dict, "a.d") == "test"
        
        # 测试不存在的路径
        assert safe_get(test_dict, "a.b.e") is None
        assert safe_get(test_dict, "x.y.z") is None
        
        # 测试默认值
        assert safe_get(test_dict, "a.b.e", 0) == 0
        assert safe_get(test_dict, "x.y.z", "default") == "default"
        
        # 测试空字典
        assert safe_get({}, "a.b.c") is None
    
    def test_format_number(self):
        """测试数字格式化功能"""
        # 测试基本格式化
        assert format_number(1) == "1"
        
        # 测试带填充的格式化
        assert format_number(1, 3) == "001"
        assert format_number(10, 3) == "010"
        assert format_number(100, 3) == "100"
        assert format_number(1000, 3) == "1000"
    
    def test_sleep_with_random_delay(self):
        """测试随机延迟睡眠功能"""
        # 测试睡眠功能（实际执行，验证不抛出异常）
        import time
        
        start_time = time.time()
        sleep_with_random_delay(0.1, 0.2)
        end_time = time.time()
        
        # 验证睡眠了指定范围内的时间
        elapsed = end_time - start_time
        assert 0.1 <= elapsed <= 0.3  # 允许一定误差


if __name__ == "__main__":
    pytest.main([__file__])
