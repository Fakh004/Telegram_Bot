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

import asyncio
from aiogram import Bot , Dispatcher 
from aiogram.types import (Message, ReplyKeyboardMarkup , KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton,CallbackQuery)
from aiogram.filters import Command 
from aiogram.fsm.context import FSMContext
from database import DatabaseConfig, User , Book, Review
from state import State_book , AddBook , UpdateBook, AddReview
from state import DeleteBook , DeleteReview , GetReview , GetUserReviews


bot = Bot ("8454951520:AAGVQQkz3ueWFlEqx_NAr2NAO_nw3PxaMM8")
dp = Dispatcher ()



db = DatabaseConfig(
    username="postgres",
    password="12345678",
    db_name="Ges04"
)


admin_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="➕ Добавить книгу")],
         [KeyboardButton(text="👀 Смотреть отзывы пользователей" )], [KeyboardButton(text="👀 Посмотрет все книги")] 
    ], 
    resize_keyboard=True
)

user_keyboard = ReplyKeyboardMarkup (
    keyboard= [
        [KeyboardButton(text="📚 Список книг")], [KeyboardButton(text="➕ Добавить отзыв")], 
        [ KeyboardButton(text="📝 Мои отзывы" )]
          
    ],
    resize_keyboard=True 

)


@dp.message(Command("start"))
async def start_handler(msg: Message , state : FSMContext):
    if msg. from_user. first_name is None or msg. from_user. last_name is None:
        await state.set_state (State_book.full_name)
        await msg.answer ("Enter your fullname" ,)
        
    
    fullname = str(msg.from_user.first_name) + " " + str(msg.from_user.last_name)
    user = User (
        username=fullname ,
        telegram_id = msg.from_user.id,
        db=db
    )
    if  await user.is_admin():
        keyboard = admin_keyboard
    else:
        keyboard = user_keyboard


    if await  user.exist():
        await msg.answer ('Welcome!' , reply_markup=keyboard)
        return
    
    await user.save()
    await msg.answer ('You register to our library bot!')

@dp.message (State_book.full_name)
async def full_name (msg: Message , state : FSMContext):
    await state.update_data (fullname = msg.text)
    data = await state.get_data()
    user = User (
        username=data["fullname"], 
        telegram_id=msg.from_user.id,
        db=db

    )

    if await user.is_admin():
        keyboard = admin_keyboard
    else:
        keyboard = user_keyboard
    

    if await  user.exist():
        await msg.answer ('Welcome!' , reply_markup=keyboard)
        return
    
    await user.save()
    await msg.answer ('You register to our library bot!' , reply_markup=keyboard)


@dp.message (lambda m: m.text == "➕ Добавить книгу") 
async def add_book_title(msg:Message, state: FSMContext):
    await state.set_state(AddBook.title)
    await msg.answer("Enter your title name")

@dp.message (AddBook.title) 
async def add_book_author(msg:Message, state: FSMContext):
    await state.update_data(title=msg.text)
    await state.set_state(AddBook.author)
    await msg.answer("Enter the author's name")

@dp.message (AddBook.author) 
async def add_book_year(msg:Message, state: FSMContext):
    await state.update_data(author=msg.text)
    await state.set_state(AddBook.year)
    await msg.answer("Enter the publication year")

@dp.message (AddBook.year) 
async def finish_add_book(msg: Message, state: FSMContext):
    await state.update_data(year=msg.text)
    data = await state.get_data()
    book = Book(
        title=data["title"],
        author=data["author"],
        year=data["year"],
        db=db  
    )
    await msg.answer("You added the book successfully.")
    await book.add_book()
    await state.clear()


@dp.message (lambda m : m.text == "Обновит книгу")
async def update_book (msg: Message , state : FSMContext):
    await state.set_data(UpdateBook.title)
    await msg.answer ("Обновит title ")


@dp.message (AddBook.title) 
async def add_book_author(msg:Message, state: FSMContext):
    await state.update_data(title=msg.text)
    await state.set_state(AddBook.author)
    await msg.answer(" Обновит author's name")

@dp.message (AddBook.author) 
async def add_book_year(msg:Message, state: FSMContext):
    await state.update_data(author=msg.text)
    await state.set_state(AddBook.year)
    await msg.answer(" Обновит publication year")


@dp.message (AddBook.year) 
async def finish_add_book(msg: Message, state: FSMContext):
    await state.update_data(year=msg.text)
    data = await state.get_data()
    book = Book(
        title=data["title"],
        author=data["author"],
        year=data["year"],
        db=db  
    )
    await msg.answer("Upddate the book successfully.")
    await book.add_book()
    await state.clear()



@dp.message (lambda m : m.text == "👀 Посмотрет все книги")
async def see_book (msg:Message):
    books = await Book.get_book (db)

    for book in books :
        book_inline = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="Delete", callback_data=f"delete_book-{book['id']}")],
                [InlineKeyboardButton(text="Update", callback_data=f"update_book-{book['id']}")]
            ]
        )
        await msg.answer (f'{book["title"]}  ::: {book["author"]}' , reply_markup=book_inline)

@dp.callback_query(lambda clb: clb.data.startswith('delete_book'))
async def delete_hendler(clb: CallbackQuery):
    book_id = int(clb.data.split('-')[1]) # baroi giriftani id az callback
    await Book.delete_book(book_id, db)
    await clb.answer('Book deleted', show_alert=True)

@dp.callback_query(lambda clb: clb.data.startswith('update_book'))
async def update_handler(clb: CallbackQuery, state: FSMContext):
    book_id = int(clb.data.split('-')[1])
    await state.set_data({"book_id": book_id})
    await state.set_state(UpdateBook.title)
    await clb.message.answer("Enter new title")

@dp.message(UpdateBook.title)
async def update_book_author(msg: Message, state: FSMContext):
    await state.update_data(title=msg.text)
    await state.set_state(UpdateBook.author)
    await msg.answer("Enter new author's name")

@dp.message(UpdateBook.author)
async def update_book_year(msg: Message, state: FSMContext):
    await state.update_data(author=msg.text)
    await state.set_state(UpdateBook.year)
    await msg.answer("Enter new publication year")

@dp.message(UpdateBook.year)
async def finish_update_book(msg: Message, state: FSMContext):
    await state.update_data(year=msg.text)
    data = await state.get_data()
    book_id = data["book_id"]
    # Here you would typically call a method to update the book in the database
    await Book.update_book(book_id, data["title"], data["author"], int(data["year"]), db)
    await msg.answer("Book updated successfully.")
    await state.clear()

@dp.message(lambda m: m.text == "👀 Посмотреть все отзывы")
async def see_all_reviews(msg: Message):
    reviews = await Review.get_all_reviews(db)
    for review in reviews:
        await msg.answer(f"Отзыв на книгу {review['title']} от {review['fullname']}: {review['review_text']}")
    if not reviews:
        await msg.answer("Нет отзывов.")
        return

@dp.message(lambda m: m.text == "📚 Список книг")
async def see_books(msg: Message):
    books = await Book.get_book(db)
    for book in books:
        await msg.answer(f"Книга: {book['title']} от {book['author']} ({book['year']})", reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="➕ Добавить отзыв", callback_data=f"add_review-{book['id']}")]
            ]
        ))
    if not books:
        await msg.answer("Нет доступных книг.")
    return

@dp.callback_query(lambda clb: clb.data.startswith('add_review'))
async def add_review_callback(clb: CallbackQuery, state: FSMContext):
    book_id = int(clb.data.split('-')[1])
    await state.update_data(book_id=book_id)
    await state.set_state(AddReview.review_text)
    await clb.message.answer("Введите текст вашего отзыва:")

@dp.message(lambda m: m.text == "➕ Добавить отзыв")
async def add_review_start(msg: Message, state: FSMContext):
    await state.set_state(AddReview.book_id)
    await msg.answer("Введите ID книги, на которую хотите оставить отзыв:")


@dp.message(AddReview.book_id)
async def add_review_text(msg: Message, state: FSMContext):
    await state.update_data(book_id=msg.text)
    await state.set_state(AddReview.review_text)
    await msg.answer("Введите текст вашего отзыва:")

@dp.message(AddReview.review_text)
async def finish_add_review(msg: Message, state: FSMContext):
    await state.update_data(review_text=msg.text)
    data = await state.get_data()
    review = Review(
        user_id=msg.from_user.id,
        book_id=int(data["book_id"]),
        review_text=data["review_text"],
        db=db
    )
    await review.add_review()
    await msg.answer('Review added!')
    await state.clear()

@dp.message(lambda m: m.text == "➕ Добавить отзыв")
async def add_review_start(msg: Message, state: FSMContext):
    await state.set_state(AddReview.book_id)
    await msg.answer("Введите ID книги, на которую хотите оставить отзыв:")

@dp.message(AddReview.book_id)
async def add_review_text(msg: Message, state: FSMContext):
    await state.update_data(book_id=msg.text)
    await msg.answer("Введите текст вашего отзыва:")
    await state.set_state(AddReview.review_text)


@dp.message(AddReview.review_text)
async def finish_add_review(msg: Message, state: FSMContext):
    await state.update_data(review_text=msg.text)
    data = await state.get_data()
    review = Review(
        user_id=msg.from_user.id,
        book_id=int(data["book_id"]),
        review_text=data["review_text"],
        db=db
    )
 
    await review.add_review()
    await msg.answer("Ваш отзыв успешно добавлен.")
    await state.clear()


@dp.message(lambda m: m.text == "📝 Мои отзывы")
async def see_my_reviews(msg: Message):
    reviews = await Review.get_review_by_id(tg_id=msg.from_user.id, db=db)
    for review in reviews:
        await msg.answer(f"Отзыв на книгу {review['title']} от {review['fullname']}: {review['review_text']}")
    if not reviews:
        await msg.answer("У вас нет отзывов.")
    return


async def main():
    await db.connect()
    await db.create_tables()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

