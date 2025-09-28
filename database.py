# 📌 Задача: Telegram Book Club Bot 📚

# Описание:
# Нужно разработать телеграм-бота для книжного клуба.
# У бота есть пользователи (читатели) и админ (организатор клуба).
# - Пользователь может смотреть список доступных книг, добавлять их в свой список "хочу прочитать" и оставлять отзывы.
# - Админ может добавлять книги, удалять книги и просматривать отзывы пользователей.

# ---

# Таблицы в Postgres:

# -- Пользователи
# CREATE TABLE users (
#     id SERIAL PRIMARY KEY,
#     tg_id BIGINT UNIQUE NOT NULL,
#     fullname VARCHAR(100) NOT NULL,
#     is_admin BOOLEAN DEFAULT FALSE
# );

# -- Книги
# CREATE TABLE books (
#     id SERIAL PRIMARY KEY,
#     title VARCHAR(200) NOT NULL,
#     author VARCHAR(150),
#     year INT
# );

# -- Отзывы пользователей
# CREATE TABLE reviews (
#     id SERIAL PRIMARY KEY,
#     user_id INT REFERENCES users(id) ON DELETE CASCADE,
#     book_id INT REFERENCES books(id) ON DELETE CASCADE,
#     review_text TEXT NOT NULL,
#     created_at TIMESTAMP DEFAULT NOW()
# );

# ---

# Функционал:

# 👤 Пользовательская часть
# 1. При старте бот спрашивает имя пользователя и сохраняет его в таблицу users.
# 2. Главное меню:
#    - 📚 Список книг (Reply)
#    - ➕ Добавить отзыв (Inline)
#    - 📝 Мои отзывы (Reply(
# 3. Список книг — бот достает список книг из books и отправляет пользователю.
# 4. Добавить отзыв — бот переходит в state, просит выбрать книгу (по ID), затем ввести текст отзыва → сохраняет в reviews.
# 5. Мои отзывы — бот достает все отзывы пользователя.

# 👨‍💼 Админская часть
# (доступно, если is_admin = TRUE у пользователя)
# 1. Главное меню админа:
#    - ➕ Добавить книгу (Reply)
#    - ❌ Удалить книгу (Inline)
#    - 👀 Смотреть отзывы пользователей (Reply)
# 2. Добавить книгу — бот в state спрашивает название, автора и год → сохраняет в books.
# 3. Удалить книгу — бот выводит список книг и просит ввести ID для удаления.
# 4. Смотреть отзывы пользователей — бот выводит список отзывов с именем пользователя и названием книги.

# ---

# Используемые технологии:
# - aiogram 3.x: Router, State, ReplyKeyboard
# - Postgres: хранение пользователей, книг и отзывов
# - asyncpg (или psycopg) для работы с БД

import asyncpg

class DatabaseConfig:
    def __init__(self, username: str, password: str, db_name: str, host: str = "localhost", port: int = 5432):
        self.username = username
        self.password = password
        self.db_name = db_name
        self.host = host
        self.port = port
        self.pool = None

    async def connect(self):
        try:
            self.pool = await asyncpg.create_pool(
                user=self.username,
                password=self.password,
                database=self.db_name,
                host=self.host,
                port=self.port
            )
        except Exception as e:
            print("Error from connect !!!", e)

    async def close(self):
        if self.pool:
            await self.pool.close()


    async def create_tables(self):
        try:
            async with self.pool.acquire() as conn:
                await conn.execute("""
                    CREATE TABLE  IF NOT EXISTS  users (
                        id SERIAL PRIMARY KEY,
                        tg_id BIGINT UNIQUE NOT NULL,
                        fullname VARCHAR(100) NOT NULL,
                        is_admin BOOLEAN DEFAULT FALSE
                    );
                    
                    CREATE TABLE  IF NOT EXISTS books (
                        id SERIAL PRIMARY KEY,
                        title VARCHAR(200) NOT NULL,
                        author VARCHAR(150),
                        year INT
                    );   
                    CREATE TABLE  IF NOT EXISTS reviews (
                        id SERIAL PRIMARY KEY,
                        user_id INT REFERENCES users(id) ON DELETE CASCADE,
                        book_id INT REFERENCES books(id) ON DELETE CASCADE,
                        review_text TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT NOW()
                    );     
                """)
        except Exception as e:
            print("Error from create_tables !!!!", e)

class User : 
    def __init__(self , username , telegram_id , db : DatabaseConfig):
        self.username = username
        self.telegram_id = telegram_id
        self.db = db
    async def save(self):
        try:
            async with self.db.pool.acquire() as conn:
                await conn.execute("""
                    INSERT INTO users (fullname ,tg_id) VALUES ($1 ,$2)
                """, self.username, self.telegram_id)
        except Exception as e:
            print("Error from save!!!!", e)


    async def exist (self):
        try :
            async with self.db.pool.acquire () as conn : 
                user = await conn.fetchval ("""
                    SELECT id FROM users WHERE tg_id=$1;
 """ , self.telegram_id)
                return user
        except Exception as e  : 
            print ("Error from  exist " , e )



    async def is_admin  (self):
        try :
            async with self.db.pool.acquire () as conn : 
                user = await conn.fetchval ("""
                    SELECT is_admin  FROM users WHERE tg_id=$1;
 """ , self.telegram_id)
                return user
        except Exception as e  : 
            print ("Error from  exist " , e )
    

class Book :

    def __init__(self , title , author , year , db : DatabaseConfig ) :
        self.title = title 
        self.athor = author 
        self.year = year
        self.db = db


    async def add_book (self):
        try : 
            async with self.db.pool.acquire () as conn : 
                await conn.execute ("""
                    INSERT INTO books (title ,author , year) VALUES ($1 ,$2 , $3)
""" ,self.title , self.athor , int(self.year))
        except Exception as e : 
            print ("Error from add_book !!! " , e)
            
    @classmethod
    async def get_book ( cls ,db:DatabaseConfig) : 
        try : 
            async with db.pool.acquire() as conn:
                books = await conn.fetch ("""
                    SELECT * FROM books
""")
                return books
        except Exception as e : 
            print ("Error from get_book " , e)

    @classmethod
    async def delete_book ( cls, id , db:DatabaseConfig) : 
        try : 
            async with db.pool.acquire() as conn:
                 await conn.execute ("""
                DELETE FROM books WHERE id  = $1;

""", id)
        except Exception as e : 
            print ("Error from get_book " , e)

  
    @staticmethod
    async def update_book(book_id: int, title: str, author: str, year: int, db: DatabaseConfig):
        try:
            async with db.pool.acquire() as conn:
                await conn.execute(
                    "UPDATE books SET title = $1, author = $2, year = $3 WHERE id = $4",
                    title, author, year, book_id
                )
        except Exception as e:
            print("Error from update_book !!! ", e)

class Admin : 
    def __init__(self , telegram_id , db : DatabaseConfig):
        self.telegram_id = telegram_id
        self.db = db

    async def is_admin  (self):
        try :
            async with self.db.pool.acquire () as conn : 
                user = await conn.fetchval ("""
                    SELECT is_admin  FROM users WHERE tg_id=$1;
 """ , self.telegram_id)
                return user
        except Exception as e  : 
            print ("Error from  exist " , e )
    
class Review :
    def __init__(self , user_id , book_id , review_text , db : DatabaseConfig):
        self.user_id = user_id
        self.book_id = book_id
        self.review_text = review_text
        self.db = db

    async def add_review (self):
        try : 
            async with self.db.pool.acquire () as conn : 
                await conn.execute ("""
                    INSERT INTO reviews (user_id ,book_id , review_text) 
                    VALUES ((SELECT id FROM users WHERE tg_id=$1) ,$2 , $3)
""" ,self.user_id , self.book_id , self.review_text)
        except Exception as e : 
            print ("Error from add_review !!! " , e)

    @classmethod
    async def get_reviews_by_user ( cls , user_id , db:DatabaseConfig) : 
        try : 
            async with db.pool.acquire() as conn:
                reviews = await conn.fetch ("""
                    SELECT r.id, b.title, r.review_text, r.created_at
                    FROM reviews r
                    JOIN books b ON r.book_id = b.id
                    WHERE r.user_id = $1
""", user_id)
                return reviews
        except Exception as e : 
            print ("Error from get_reviews_by_user " , e)

    @classmethod
    async def get_all_reviews ( cls , db:DatabaseConfig) : 
        try : 
            async with db.pool.acquire() as conn:
                reviews = await conn.fetch ("""
                    SELECT r.id, u.fullname, b.title, r.review_text, r.created_at
                    FROM reviews r
                    JOIN users u ON r.user_id = u.id
                    JOIN books b ON r.book_id = b.id
""")
                return reviews
        except Exception as e : 
            print ("Error from get_all_reviews " , e)

    @classmethod
    async def delete_review ( cls, id , db:DatabaseConfig) : 
        try : 
            async with db.pool.acquire() as conn:
                 await conn.execute ("""
                DELETE FROM reviews WHERE id  = $1;

""", id)
        except Exception as e : 
            print ("Error from delete_review " , e)

    @classmethod
    async def get_review_by_id ( cls , tg_id , db:DatabaseConfig) : 
        try : 
            async with db.pool.acquire() as conn:
                review = await conn.fetch ("""
                    SELECT r.id, u.fullname, b.title, r.review_text, r.created_at
                    FROM reviews r
                    JOIN users u ON r.user_id = u.id
                    JOIN books b ON r.book_id = b.id
                    WHERE u.tg_id = $1
""", tg_id)
                return review
        except Exception as e : 
            print ("Error from get_review_by_id " , e)        

# class GetReview :
#     def __init__(self , review_id , db : DatabaseConfig):
#         self.review_id = review_id
#         self.db = db
    
        


