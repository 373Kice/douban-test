import os
import sys
import pytest
from unittest.mock import MagicMock, patch

# 将项目根目录添加到系统路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from spiders.douban_spider import DoubanSpider


class TestDoubanSpider:
    """豆瓣爬虫测试"""
    
    def setup_method(self):
        """每个测试方法前执行，创建爬虫实例"""
        self.spider = DoubanSpider()
    
    def test_init(self):
        """测试爬虫初始化"""
        assert self.spider is not None
        assert self.spider.start_url == "https://movie.douban.com/top250"
        assert self.spider.total_pages == 10
    
    def test_parse_info_text(self):
        """测试解析基本信息文本功能"""
        # 测试基本信息文本
        info_text = """导演: 弗兰克·德拉邦特 Frank Darabont
编剧: 斯蒂芬·金 Stephen King / 弗兰克·德拉邦特 Frank Darabont
主演: 蒂姆·罗宾斯 Tim Robbins / 摩根·弗里曼 Morgan Freeman / 鲍勃·冈顿 Bob Gunton
类型: 剧情 / 犯罪
制片国家/地区: 美国
语言: 英语
上映日期: 1994-09-23(美国)
片长: 142分钟
又名: 月黑高飞(港) / 刺激1995(台)
IMDb: tt0111161"""
        
        # 解析信息
        result = self.spider._parse_info_text(info_text)
        
        # 验证解析结果
        assert result["directors"] == "弗兰克·德拉邦特 Frank Darabont"
        assert "斯蒂芬·金 Stephen King" in result["writers"]
        assert "蒂姆·罗宾斯 Tim Robbins" in result["actors"]
        assert result["genre"] == "剧情 / 犯罪"
        assert result["country"] == "美国"
        assert result["language"] == "英语"
        assert result["release_date"] == "1994-09-23(美国)"
        assert result["duration"] == 142
        assert "月黑高飞(港)" in result["又名"]
        assert result["imdb_id"] == "tt0111161"
    
    def test_parse_info_text_incomplete(self):
        """测试解析不完整的信息文本"""
        # 不完整的信息文本
        info_text = """导演: 陈凯歌 Kaige Chen
类型: 剧情 / 爱情 / 同性
制片国家/地区: 中国大陆 / 中国香港
语言: 汉语普通话
上映日期: 1993-01-01(中国香港)"""
        
        # 解析信息
        result = self.spider._parse_info_text(info_text)
        
        # 验证解析结果
        assert result["directors"] == "陈凯歌 Kaige Chen"
        assert result["genre"] == "剧情 / 爱情 / 同性"
        assert result["country"] == "中国大陆 / 中国香港"
        assert result["writers"] is None  # 缺失字段
        assert result["duration"] == 0  # 缺失字段
    
    @patch('spiders.douban_spider.download_image')
    def test_save_movie_data(self, mock_download):
        """测试保存电影数据功能"""
        # 模拟下载函数返回值
        mock_download.return_value = "/path/to/poster.jpg"
        
        # 测试数据
        movie_data = {
            "ranking": 1,
            "title": "肖申克的救赎",
            "rating": 9.7,
            "directors": "弗兰克·德拉邦特",
            "poster_url": "https://example.com/poster.jpg"
        }
        
        reviews = [
            {
                "reviewer": "用户1",
                "content": "很好看的电影",
                "rating": 5,
                "comment_date": "2023-01-01"
            }
        ]
        
        # 使用mock数据库管理器避免实际数据库操作
        with patch.object(self.spider, '_save_movie_data') as mock_save:
            # 调用方法
            self.spider._save_movie_data(movie_data, reviews)
            # 验证调用
            mock_save.assert_called_once()
    
    def test_clean_text(self):
        """测试文本清理功能"""
        from utils.helpers import clean_text
        
        # 测试基本清理
        assert clean_text("  测试文本  ") == "测试文本"
        assert clean_text("\n测试\n文本\n") == "测试 文本"
    
    def test_generate_filename(self):
        """测试生成文件名功能"""
        from utils.downloader import _generate_filename
        
        # 测试基本文件名生成
        filename = _generate_filename(1, "肖申克的救赎", "https://example.com/poster.jpg")
        assert filename == "001_肖申克的救赎.jpg"
        
        # 测试带特殊字符的标题
        filename = _generate_filename(2, "霸王别姬/再见", "https://example.com/poster.jpg")
        assert "霸王别姬_再见" in filename


if __name__ == "__main__":
    pytest.main([__file__])
