-- 豆瓣Top250电影数据库初始化脚本

-- 创建电影表
CREATE TABLE IF NOT EXISTS movies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ranking INTEGER NOT NULL,
    title TEXT NOT NULL,
    original_title TEXT,
    rating REAL NOT NULL,
    directors TEXT NOT NULL,
    writers TEXT,
    actors TEXT,
    genre TEXT,
    country TEXT,
    language TEXT,
    release_date TEXT,
    duration INTEGER,
    又名 TEXT,
    imdb_id TEXT,
    description TEXT,
    poster_url TEXT,
    poster_path TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(ranking) ON CONFLICT REPLACE
);

-- 创建评论表
CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    movie_id INTEGER NOT NULL,
    reviewer TEXT,
    content TEXT NOT NULL,
    rating INTEGER,
    comment_date TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (movie_id) REFERENCES movies(id) ON DELETE CASCADE
);

-- 创建索引，提高查询效率
CREATE INDEX IF NOT EXISTS idx_movies_ranking ON movies(ranking);
CREATE INDEX IF NOT EXISTS idx_movies_title ON movies(title);
CREATE INDEX IF NOT EXISTS idx_reviews_movie_id ON reviews(movie_id);
