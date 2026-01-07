import os
import sys
import pytest
import tempfile
from datetime import datetime

# 将项目根目录添加到系统路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_manager import DBManager
from database.db_manager import db_manager as global_db_manager


class TestDBManager:
    """数据库管理类测试"""
    
    def setup_method(self):
        """每个测试方法前执行，创建临时数据库"""
        # 创建临时文件作为测试数据库
        self.temp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.temp_db_path = self.temp_db.name
        self.temp_db.close()
        
        # 创建新的DBManager实例，使用临时数据库
        self.db_manager = DBManager()
        # 替换默认数据库路径
        self.db_manager.db_path = self.temp_db_path
        # 重新初始化数据库
        self.db_manager._init_database()
    
    def teardown_method(self):
        """每个测试方法后执行，清理临时数据库"""
        # 关闭数据库连接
        self.db_manager.close()
        # 删除临时数据库文件
        if os.path.exists(self.temp_db_path):
            os.unlink(self.temp_db_path)
    
    def test_singleton_pattern(self):
        """测试单例模式"""
        db_manager1 = DBManager()
        db_manager2 = DBManager()
        assert db_manager1 is db_manager2
    
    def test_insert_and_get_movie(self):
        """测试插入和获取电影数据"""
        # 测试数据
        movie_data = {
            "ranking": 1,
            "title": "肖申克的救赎",
            "original_title": "The Shawshank Redemption",
            "rating": 9.7,
            "directors": "弗兰克·德拉邦特",
            "writers": "斯蒂芬·金 / 弗兰克·德拉邦特",
            "actors": "蒂姆·罗宾斯 / 摩根·弗里曼",
            "genre": "剧情 / 犯罪",
            "country": "美国",
            "language": "英语",
            "release_date": "1994-09-23(美国)",
            "duration": 142,
            "又名": "月黑高飞(港) / 刺激1995(台)",
            "imdb_id": "tt0111161",
            "description": "20世纪40年代末，小有成就的青年银行家安迪（蒂姆·罗宾斯 Tim Robbins 饰）因涉嫌杀害妻子及她的情人而锒铛入狱。在这座名为肖申克的监狱内，希望似乎虚无缥缈，终身监禁的惩罚无疑注定了安迪接下来灰暗绝望的人生。未过多久，安迪尝试接近囚犯中颇有声望的瑞德（摩根·弗里曼 Morgan Freeman 饰），请求对方帮自己搞来小锤子。以此为契机，二人逐渐熟稔，安迪也仿佛在鱼龙混杂、罪恶横生的牢狱中找到属于自己的求生之道。他利用自身的专业知识，帮助监狱管理层逃税、洗黑钱，同时凭借与瑞德的交往在犯人中间也渐渐受到礼遇。表面看来，他已如瑞德那样对那堵高墙从憎恨转为处之泰然，但是对自由的渴望仍促使他朝着心中的希望和目标前进。而关于其罪行的真相，似乎更使这一切朝前推进了一步……",
            "poster_url": "https://img2.doubanio.com/view/photo/s_ratio_poster/public/p480747492.jpg",
            "poster_path": "/path/to/poster.jpg"
        }
        
        # 插入电影数据
        movie_id = self.db_manager.insert_movie(movie_data)
        assert movie_id is not None
        
        # 获取电影数据
        retrieved_movie = self.db_manager.get_movie_by_ranking(1)
        assert retrieved_movie is not None
        assert retrieved_movie["ranking"] == 1
        assert retrieved_movie["title"] == "肖申克的救赎"
        assert retrieved_movie["rating"] == 9.7
        assert retrieved_movie["directors"] == "弗兰克·德拉邦特"
    
    def test_update_movie(self):
        """测试更新电影数据"""
        # 初始数据
        movie_data = {
            "ranking": 2,
            "title": "霸王别姬",
            "rating": 9.6,
            "directors": "陈凯歌",
            "poster_url": "https://img2.doubanio.com/view/photo/s_ratio_poster/public/p2561716440.jpg"
        }
        
        # 插入数据
        movie_id1 = self.db_manager.insert_movie(movie_data)
        
        # 更新数据
        updated_data = movie_data.copy()
        updated_data["rating"] = 9.7
        updated_data["actors"] = "张国荣 / 张丰毅 / 巩俐"
        
        movie_id2 = self.db_manager.insert_movie(updated_data)
        
        # 验证更新
        retrieved_movie = self.db_manager.get_movie_by_ranking(2)
        assert retrieved_movie["rating"] == 9.7
        assert retrieved_movie["actors"] == "张国荣 / 张丰毅 / 巩俐"
    
    def test_get_movie_count(self):
        """测试获取电影总数"""
        # 初始数量应为0
        assert self.db_manager.get_movie_count() == 0
        
        # 插入一条数据
        movie_data = {
            "ranking": 1,
            "title": "测试电影",
            "rating": 8.5,
            "directors": "测试导演"
        }
        self.db_manager.insert_movie(movie_data)
        
        # 数量应为1
        assert self.db_manager.get_movie_count() == 1
        
        # 插入另一条数据
        movie_data2 = {
            "ranking": 2,
            "title": "测试电影2",
            "rating": 8.0,
            "directors": "测试导演2"
        }
        self.db_manager.insert_movie(movie_data2)
        
        # 数量应为2
        assert self.db_manager.get_movie_count() == 2
    
    def test_insert_reviews(self):
        """测试插入评论数据"""
        # 先插入电影
        movie_data = {
            "ranking": 1,
            "title": "测试电影",
            "rating": 8.5,
            "directors": "测试导演"
        }
        movie_id = self.db_manager.insert_movie(movie_data)
        
        # 评论数据
        reviews = [
            {
                "reviewer": "用户1",
                "content": "很好看的电影",
                "rating": 5,
                "comment_date": "2023-01-01"
            },
            {
                "reviewer": "用户2",
                "content": "一般般",
                "rating": 3,
                "comment_date": "2023-01-02"
            }
        ]
        
        # 插入评论
        self.db_manager.insert_reviews(movie_id, reviews)
        
        # TODO: 添加获取评论的测试，需要先实现get_reviews方法
    
    def test_get_all_movies(self):
        """测试获取所有电影"""
        # 插入多条数据
        for i in range(5):
            movie_data = {
                "ranking": i + 1,
                "title": f"测试电影{i + 1}",
                "rating": 8.0 + i * 0.1,
                "directors": f"测试导演{i + 1}"
            }
            self.db_manager.insert_movie(movie_data)
        
        # 获取所有电影
        all_movies = self.db_manager.get_all_movies()
        assert len(all_movies) == 5
        assert all_movies[0]["ranking"] == 1
        assert all_movies[-1]["ranking"] == 5
        
        # 按排名排序
        for i, movie in enumerate(all_movies):
            assert movie["ranking"] == i + 1


if __name__ == "__main__":
    pytest.main([__file__])
