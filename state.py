from aiogram.fsm.state import StatesGroup, State 

class  State_book (StatesGroup): 
    full_name = State()

class AddBook (StatesGroup):
    title = State()
    author = State()
    year = State()

class UpdateBook (StatesGroup):
    title = State()
    author = State()
    year = State()

class AddReview (StatesGroup):
    book_id = State()
    review_text = State()

class DeleteBook (StatesGroup):
    book_id = State()
class DeleteReview (StatesGroup):
    review_id = State()
class GetReview (StatesGroup):
    review_id = State()
class GetUserReviews (StatesGroup):
    user_id = State()
class AddReview (StatesGroup):
    book_id = State()
    review_text = State()

