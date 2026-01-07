import sqlite3
import os
import logging
from contextlib import contextmanager
from typing import List, Dict, Any, Optional

from config.settings import config

logger = logging.getLogger(__name__)


class DBManager:
    """
    数据库管理类，采用单例模式
    负责数据库连接管理、数据插入、查询等操作
    """
    
    _instance = None
    _initialized = False
    
    def __new__(cls, *args, **kwargs):
        """单例模式实现"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """初始化数据库连接"""
        if self._initialized:
            return
        
        self.db_path = config.database.DB_PATH
        self._conn = None
        self._cursor = None
        
        # 确保数据库目录存在
        db_dir = os.path.dirname(self.db_path)
        if not os.path.exists(db_dir):
            os.makedirs(db_dir)
            logger.info(f"Created database directory: {db_dir}")
        
        # 初始化数据库
        self._init_database()
        self._initialized = True
    
    def _init_database(self):
        """初始化数据库，创建表结构"""
        try:
            # 读取并执行初始化脚本
            schema_path = os.path.join(os.path.dirname(self.db_path), "schema.sql")
            with open(schema_path, "r", encoding="utf-8") as f:
                schema_sql = f.read()
            
            with self._get_connection() as conn:
                conn.executescript(schema_sql)
                logger.info("Database schema initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            raise
    
    @contextmanager
    def _get_connection(self):
        """获取数据库连接上下文管理器"""
        conn = self._create_connection()
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Database operation failed, rolled back: {e}")
            raise
        finally:
            conn.close()
    
    def _create_connection(self) -> sqlite3.Connection:
        """创建数据库连接"""
        try:
            conn = sqlite3.connect(
                self.db_path,
                timeout=config.database.CONNECT_TIMEOUT,
                detect_types=sqlite3.PARSE_DECLTYPES
            )
            # 设置PRAGMA配置
            conn.execute("PRAGMA foreign_keys = ON")
            conn.execute("PRAGMA synchronous = NORMAL")
            conn.execute("PRAGMA journal_mode = WAL")
            
            return conn
        except Exception as e:
            logger.error(f"Failed to create database connection: {e}")
            raise
    
    def insert_movie(self, movie_data: Dict[str, Any]) -> int:
        """
        插入或更新电影数据
        
        Args:
            movie_data: 电影数据字典
            
        Returns:
            插入或更新的电影ID
        """
        try:
            with self._get_connection() as conn:
                # 检查电影是否已存在
                existing_movie = conn.execute(
                    "SELECT id FROM movies WHERE ranking = ?",
                    (movie_data["ranking"],)
                ).fetchone()
                
                if existing_movie:
                    # 更新现有电影
                    sql = """
                    UPDATE movies 
                    SET title = ?, original_title = ?, rating = ?, directors = ?, 
                        writers = ?, actors = ?, genre = ?, country = ?, 
                        language = ?, release_date = ?, duration = ?, 又名 = ?, 
                        imdb_id = ?, description = ?, poster_url = ?, 
                        poster_path = ?, updated_at = CURRENT_TIMESTAMP 
                    WHERE ranking = ?
                    """
                    conn.execute(sql, (
                        movie_data["title"],
                        movie_data.get("original_title"),
                        movie_data["rating"],
                        movie_data["directors"],
                        movie_data.get("writers"),
                        movie_data.get("actors"),
                        movie_data.get("genre"),
                        movie_data.get("country"),
                        movie_data.get("language"),
                        movie_data.get("release_date"),
                        movie_data.get("duration"),
                        movie_data.get("又名"),
                        movie_data.get("imdb_id"),
                        movie_data.get("description"),
                        movie_data.get("poster_url"),
                        movie_data.get("poster_path"),
                        movie_data["ranking"]
                    ))
                    movie_id = existing_movie[0]
                    logger.debug(f"Updated movie: {movie_data['title']} (ID: {movie_id})")
                else:
                    # 插入新电影
                    sql = """
                    INSERT INTO movies (
                        ranking, title, original_title, rating, directors, 
                        writers, actors, genre, country, language, 
                        release_date, duration, 又名, imdb_id, description, 
                        poster_url, poster_path
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """
                    cursor = conn.execute(sql, (
                        movie_data["ranking"],
                        movie_data["title"],
                        movie_data.get("original_title"),
                        movie_data["rating"],
                        movie_data["directors"],
                        movie_data.get("writers"),
                        movie_data.get("actors"),
                        movie_data.get("genre"),
                        movie_data.get("country"),
                        movie_data.get("language"),
                        movie_data.get("release_date"),
                        movie_data.get("duration"),
                        movie_data.get("又名"),
                        movie_data.get("imdb_id"),
                        movie_data.get("description"),
                        movie_data.get("poster_url"),
                        movie_data.get("poster_path")
                    ))
                    movie_id = cursor.lastrowid
                    logger.debug(f"Inserted new movie: {movie_data['title']} (ID: {movie_id})")
                
                return movie_id
        except Exception as e:
            logger.error(f"Failed to insert/update movie {movie_data.get('title')}: {e}")
            raise
    
    def insert_reviews(self, movie_id: int, reviews: List[Dict[str, Any]]) -> None:
        """
        插入电影评论数据
        
        Args:
            movie_id: 电影ID
            reviews: 评论数据列表
        """
        if not reviews:
            return
        
        try:
            with self._get_connection() as conn:
                # 先删除该电影的现有评论
                conn.execute("DELETE FROM reviews WHERE movie_id = ?", (movie_id,))
                
                # 插入新评论
                sql = """
                INSERT INTO reviews (movie_id, reviewer, content, rating, comment_date) 
                VALUES (?, ?, ?, ?, ?)
                """
                
                review_data = []
                for review in reviews:
                    review_data.append((
                        movie_id,
                        review.get("reviewer"),
                        review["content"],
                        review.get("rating"),
                        review.get("comment_date")
                    ))
                
                conn.executemany(sql, review_data)
                logger.debug(f"Inserted {len(reviews)} reviews for movie ID: {movie_id}")
        except Exception as e:
            logger.error(f"Failed to insert reviews for movie ID {movie_id}: {e}")
            raise
    
    def get_movie_by_ranking(self, ranking: int) -> Optional[Dict[str, Any]]:
        """
        根据排名获取电影信息
        
        Args:
            ranking: 电影排名
            
        Returns:
            电影信息字典，不存在则返回None
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.execute(
                    "SELECT * FROM movies WHERE ranking = ?",
                    (ranking,)
                )
                movie = cursor.fetchone()
                
                if movie:
                    # 获取列名
                    columns = [desc[0] for desc in cursor.description]
                    return dict(zip(columns, movie))
                return None
        except Exception as e:
            logger.error(f"Failed to get movie by ranking {ranking}: {e}")
            return None
    
    def get_movie_count(self) -> int:
        """
        获取电影总数
        
        Returns:
            电影总数
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.execute("SELECT COUNT(*) FROM movies")
                return cursor.fetchone()[0]
        except Exception as e:
            logger.error(f"Failed to get movie count: {e}")
            return 0
    
    def get_all_movies(self) -> List[Dict[str, Any]]:
        """
        获取所有电影信息
        
        Returns:
            电影信息列表
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.execute("SELECT * FROM movies ORDER BY ranking")
                movies = cursor.fetchall()
                
                if movies:
                    # 获取列名
                    columns = [desc[0] for desc in cursor.description]
                    return [dict(zip(columns, movie)) for movie in movies]
                return []
        except Exception as e:
            logger.error(f"Failed to get all movies: {e}")
            return []
    
    def get_reviews_by_movie_id(self, movie_id: int) -> List[Dict[str, Any]]:
        """
        根据电影ID获取评论
        
        Args:
            movie_id: 电影ID
            
        Returns:
            评论列表
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.execute(
                    "SELECT * FROM reviews WHERE movie_id = ?",
                    (movie_id,)
                )
                reviews = cursor.fetchall()
                
                if reviews:
                    # 获取列名
                    columns = [desc[0] for desc in cursor.description]
                    return [dict(zip(columns, review)) for review in reviews]
                return []
        except Exception as e:
            logger.error(f"Failed to get reviews for movie ID {movie_id}: {e}")
            return []
    
    def close(self):
        """关闭数据库连接"""
        if self._conn:
            try:
                self._conn.close()
                logger.info("Database connection closed")
            except Exception as e:
                logger.error(f"Failed to close database connection: {e}")
            finally:
                self._conn = None
                self._cursor = None


# 创建全局数据库管理器实例
db_manager = DBManager()
