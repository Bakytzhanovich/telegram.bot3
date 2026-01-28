# import asyncio
# from aiogram import Bot,Dispatcher, types
# from aiogram.filters import CommandStart
# from aiogram.types import Message

# bot = Bot(token="8120786380:AAE7ZDLagVx2AFHss-YRswn6b0GQquTxnWg")

# dp = Dispatcher()


# @dp.message(CommandStart())
# async def start_cmd(message:types.Message)-> None:
#     await message.answer('This command was just start')

# @dp.message(CommandStart())
# async def echo(message:types.Message)-> None:
#     text: str | None = message.text
#     # await message.answer(message.text)

#     if text in ['Hello', 'hello']:
#         await message.answer('hello you too!')
#     elif text in['Bye', 'bye']:
#         await message.answer('bye you too')
#     else:
#         await message.answer(text)


# async def main()-> None:
#     await dp.start_polling(bot)

# asyncio.run(main())
# import logging
# from aiogram import Bot, Dispatcher, types
# from aiogram.filters import CommandStart
# from aiogram.types import Message
# import asyncio

# logging.basicConfig(level=logging.INFO)  # Добавляем логирование

# bot = Bot(token="8120786380:AAE7ZDLagVx2AFHss-YRswn6b0GQquTxnWg")
# dp = Dispatcher()

# @dp.message(CommandStart())
# async def start_cmd(message: Message):
#     await message.answer("Bot started!")

# @dp.message()
# async def echo(message:types.Message):

#     await message.answer(message.text)
#     await message.reply(message.text)


# async def main():
#     await dp.start_polling(bot)

# asyncio.run(main())
    # try:
    #     await dp.start_polling(bot)
    # except Exception as e:
    #     logging.error(f"Error: {e}")

# if __name__ == "__main__":
#     asyncio.run(main())


# import logging
# import asyncio
# import random
# from aiogram import Bot, Dispatcher, types
# from aiogram.filters import Command
# from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# # Настройка логирования
# logging.basicConfig(level=logging.INFO)

# # Твой токен (замени на свой или загрузи из .env файла)
# TOKEN = "8120786380:AAE7ZDLagVx2AFHss-YRswn6b0GQquTxnWg"

# bot = Bot(token=TOKEN)
# dp = Dispatcher()

# # Список слов для изучения
# words = [
#     {"word": "serendipity", "translation": "счастливая случайность", "example": "Finding a good book by accident is a serendipity."},
#     {"word": "meticulous", "translation": "дотошный, тщательный", "example": "He is very meticulous about his work."},
#     {"word": "inevitable", "translation": "неизбежный", "example": "Death is inevitable."},
#     {"word": "ephemeral", "translation": "мимолетный", "example": "Life is ephemeral, enjoy every moment."},
#     {"word": "optimize", "translation": "оптимизировать", "example": "We need to optimize our use of the existing technology."},
# ]

# # Список тестов
# quiz_questions = [
#     {
#         "question": "Как переводится слово 'serendipity'?",
#         "options": ["Случайная удача", "Грусть", "Сила", "Злоба"],
#         "correct": 0
#     },
#     {
#         "question": "Что означает 'meticulous'?",
#         "options": ["Случайный", "Тщательный", "Медленный", "Неожиданный"],
#         "correct": 1
#     }
# ]

# # Главное меню
# async def main_menu():
#     keyboard = InlineKeyboardMarkup(inline_keyboard=[
#         [InlineKeyboardButton(text="📖 Слово дня", callback_data="word")],
#         [InlineKeyboardButton(text="📝 Тест", callback_data="quiz")]
#     ])
#     return keyboard

# # Обработчик команды /start
# @dp.message(Command("start"))
# async def start_command(message: types.Message):
#     keyboard = await main_menu()
#     await message.answer("Привет! Я бот для изучения английского. Выбери действие:", reply_markup=keyboard)

# # Обработчик callback-кнопок
# @dp.callback_query()
# async def callback_handler(callback: types.CallbackQuery):
#     if callback.data == "word":
#         word = random.choice(words)
#         await callback.message.answer(f"✨ Слово дня: *{word['word']}* \nПеревод: _{word['translation']}_\nПример: {word['example']}", parse_mode="Markdown")
#     elif callback.data == "quiz":
#         question = random.choice(quiz_questions)
#         keyboard = InlineKeyboardMarkup(inline_keyboard=[
#             [InlineKeyboardButton(text=opt, callback_data=f"answer_{i}")] for i, opt in enumerate(question["options"])
#         ])
#         await callback.message.answer(question["question"], reply_markup=keyboard)
#         dp.quiz_data = question  # Запоминаем текущий тест
#     elif callback.data.startswith("answer_"):
#         selected_index = int(callback.data.split("_")[1])
#         correct_index = dp.quiz_data["correct"]
#         if selected_index == correct_index:
#             await callback.message.answer("✅ Верно!")
#         else:
#             await callback.message.answer("❌ Неправильно. Попробуй снова!")

# # Запуск бота
# async def main():
#     await dp.start_polling(bot)

# if __name__ == "__main__":
#     asyncio.run(main())


# import logging
# import asyncio
# import random
# import os
# import sqlite3
# import json
# from datetime import datetime
# from dotenv import load_dotenv
# from apscheduler.schedulers.asyncio import AsyncIOScheduler
# from aiogram import Bot, Dispatcher, types
# from aiogram.filters import Command
# from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
# from aiogram.fsm.context import FSMContext
# from aiogram.fsm.state import State, StatesGroup

# # Setup logging to file
# logging.basicConfig(
#     level=logging.INFO,
#     format='%(asctime)s - %(levelname)s - %(message)s',
#     handlers=[
#         logging.FileHandler('bot.log'),
#         logging.StreamHandler()
#     ]
# )
# logger = logging.getLogger(__name__)

# # Load environment variables
# load_dotenv()
# TOKEN = '8120786380:AAE7ZDLagVx2AFHss-YRswn6b0GQquTxnWg'
# # TOKEN = os.getenv("BOT_TOKEN")
# if not TOKEN:
#     logger.error("BOT_TOKEN not found in .env file")
#     raise ValueError("BOT_TOKEN is required")

# # Initialize bot and dispatcher
# bot = Bot(token=TOKEN)
# dp = Dispatcher()
# scheduler = AsyncIOScheduler()

# # Database setup
# def init_db():
#     conn = sqlite3.connect('english_bot.db')
#     c = conn.cursor()
#     c.execute('''CREATE TABLE IF NOT EXISTS words
#                  (id INTEGER PRIMARY KEY, word TEXT, translation TEXT, example TEXT, category TEXT)''')
#     c.execute('''CREATE TABLE IF NOT EXISTS quizzes
#                  (id INTEGER PRIMARY KEY, type TEXT, question TEXT, options TEXT, correct INTEGER, category TEXT)''')
#     c.execute('''CREATE TABLE IF NOT EXISTS user_progress
#                  (user_id INTEGER PRIMARY KEY, learned_words TEXT, quiz_scores TEXT, preferred_category TEXT)''')
#     # Insert sample data if tables are empty
#     c.execute("SELECT COUNT(*) FROM words")
#     if c.fetchone()[0] == 0:
#         sample_words = [                    
#             (1, "serendipity", "счастливая случайность", "Finding a good book by accident is a serendipity.", "general"),
#             (2, "meticulous", "дотошный, тщательный", "He is very meticulous about his work.", "business"),
#             (3, "inevitable", "неизбежный", "Death is inevitable.", "general"),
#             (4, "ephemeral", "мимолетный", "Life is ephemeral, enjoy every moment.", "general"),
#             (5, "optimize", "оптимизировать", "We need to optimize our use of the existing technology.", "business"),
#             (6, "father", "папа", "Father is the best person in the world.", "general"),
#         ]
#         c.executemany("INSERT INTO words VALUES (?, ?, ?, ?, ?)", sample_words)
#     c.execute("SELECT COUNT(*) FROM quizzes")
#     if c.fetchone()[0] == 0:
#         sample_quizzes = [
#             (1, "multiple_choice", "Как переводится слово 'serendipity'?", json.dumps(["Случайная удача", "Грусть", "Сила", "Злоба"]), 0, "general"),
#             (2, "multiple_choice", "Что означает 'meticulous'?", json.dumps(["Случайный", "Тщательный", "Медленный", "Неожиданный"]), 1, "business"),
#             (3, "match", "Подберите перевод для слова 'ephemeral':", json.dumps(["мимолетный", "неизбежный", "тщательный", "оптимизировать"]), 0, "general"),
#         ]
#         c.executemany("INSERT INTO quizzes VALUES (?, ?, ?, ?, ?, ?)", sample_quizzes)
#     conn.commit()
#     conn.close()

# # Database helper functions
# def get_words(category=None):
#     conn = sqlite3.connect('english_bot.db')
#     c = conn.cursor()
#     query = "SELECT * FROM words" if not category else "SELECT * FROM words WHERE category = ?"
#     c.execute(query, (category,) if category else ())
#     words = [{"id": row[0], "word": row[1], "translation": row[2], "example": row[3], "category": row[4]} for row in c.fetchall()]
#     conn.close()
#     return words

# def get_quizzes(category=None):
#     conn = sqlite3.connect('english_bot.db')
#     c = conn.cursor()
#     query = "SELECT * FROM quizzes" if not category else "SELECT * FROM quizzes WHERE category = ?"
#     c.execute(query, (category,) if category else ())
#     quizzes = [
#         {"id": row[0], "type": row[1], "question": row[2], "options": json.loads(row[3]), "correct": row[4], "category": row[5]}
#         for row in c.fetchall()
#     ]
#     conn.close()
#     return quizzes

# def get_user_progress(user_id):
#     conn = sqlite3.connect('english_bot.db')
#     c = conn.cursor()
#     c.execute("SELECT * FROM user_progress WHERE user_id = ?", (user_id,))
#     row = c.fetchone()
#     if row:
#         progress = {
#             "learned_words": json.loads(row[1]) if row[1] else [],
#             "quiz_scores": json.loads(row[2]) if row[2] else [],
#             "preferred_category": row[3]
#         }
#     else:
#         progress = {"learned_words": [], "quiz_scores": [], "preferred_category": "general"}
#         c.execute("INSERT INTO user_progress (user_id, learned_words, quiz_scores, preferred_category) VALUES (?, ?, ?, ?)",
#                   (user_id, json.dumps([]), json.dumps([]), "general"))
#         conn.commit()
#     conn.close()
#     return progress

# def update_user_progress(user_id, learned_words=None, quiz_score=None, preferred_category=None):
#     conn = sqlite3.connect('english_bot.db')
#     c = conn.cursor()
#     progress = get_user_progress(user_id)
#     if learned_words is not None:
#         progress["learned_words"] = learned_words
#     if quiz_score is not None:
#         progress["quiz_scores"].append(quiz_score)
#     if preferred_category is not None:
#         progress["preferred_category"] = preferred_category
#     c.execute("UPDATE user_progress SET learned_words = ?, quiz_scores = ?, preferred_category = ? WHERE user_id = ?",
#               (json.dumps(progress["learned_words"]), json.dumps(progress["quiz_scores"]), progress["preferred_category"], user_id))
#     conn.commit()
#     conn.close()

# # FSM states
# class QuizStates(StatesGroup):
#     answering = State()
# class CategoryStates(StatesGroup):
#     selecting = State()

# # Keyboards
# def get_main_menu():
#     keyboard = InlineKeyboardMarkup(inline_keyboard=[
#         [InlineKeyboardButton(text="📖 Слово дня", callback_data="word")],
#         [InlineKeyboardButton(text="📝 Тест", callback_data="quiz")],
#         [InlineKeyboardButton(text="📊 Прогресс", callback_data="progress")],
#         [InlineKeyboardButton(text="🔄 Категория", callback_data="category")],
#         [InlineKeyboardButton(text="📚 Повторить слова", callback_data="review")]
#     ])
#     return keyboard

# def get_category_menu():
#     categories = ["general", "business"]
#     keyboard = InlineKeyboardMarkup(inline_keyboard=[
#         [InlineKeyboardButton(text=cat.capitalize(), callback_data=f"cat_{cat}")] for cat in categories
#     ])
#     return keyboard

# # Daily reminder
# async def send_daily_word():
#     conn = sqlite3.connect('english_bot.db')
#     c = conn.cursor()
#     c.execute("SELECT user_id FROM user_progress")
#     user_ids = [row[0] for row in c.fetchall()]
#     conn.close()
#     for user_id in user_ids:
#         progress = get_user_progress(user_id)
#         words = get_words(progress["preferred_category"])
#         if words:
#             word = random.choice(words)
#             try:
#                 await bot.send_message(
#                     user_id,
#                     f"🌞 Ежедневное слово: *{word['word']}* \nПеревод: _{word['translation']}_\nПример: {word['example']}",
#                     parse_mode="Markdown"
#                 )
#                 logger.info(f"Sent daily word to user {user_id}")
#             except Exception as e:
#                 logger.error(f"Failed to send daily word to user {user_id}: {e}")

# # Command handlers
# @dp.message(Command("start"))
# async def start_command(message: types.Message):
#     user_id = message.from_user.id
#     get_user_progress(user_id)  # Initialize user progress
#     keyboard = get_main_menu()
#     await message.answer("Привет! Я бот для изучения английского. Выбери действие:", reply_markup=keyboard)
#     logger.info(f"User {user_id} started the bot")

# # Callback handlers
# @dp.callback_query()
# async def callback_handler(callback: types.CallbackQuery, state: FSMContext):
#     user_id = callback.from_user.id
#     try:
#         if callback.data == "word":
#             progress = get_user_progress(user_id)
#             words = get_words(progress["preferred_category"])
#             if not words:
#                 await callback.message.answer("Слова в выбранной категории не найдены.")
#                 return
#             word = random.choice(words)
#             learned_words = progress["learned_words"]   
#             learned_words.append(word["id"])
#             update_user_progress(user_id, learned_words=learned_words)
#             await callback.message.answer(
#                 f"✨ Слово дня: *{word['word']}* \nПеревод: _{word['translation']}_\nПример: {word['example']}",
#                 parse_mode="Markdown"
#             )
#             logger.info(f"User {user_id} received word: {word['word']}")
#         elif callback.data == "quiz":
#             progress = get_user_progress(user_id)
#             quizzes = get_quizzes(progress["preferred_category"])
#             if not quizzes:
#                 await callback.message.answer("Тесты в выбранной категории не найдены.")
#                 return
#             question = random.choice(quizzes)
#             keyboard = InlineKeyboardMarkup(inline_keyboard=[
#                 [InlineKeyboardButton(text=opt, callback_data=f"answer_{i}")] for i, opt in enumerate(question["options"])
#             ])
#             await callback.message.answer(question["question"], reply_markup=keyboard)
#             await state.set_state(QuizStates.answering)
#             await state.update_data(question=question)
#             logger.info(f"User {user_id} started quiz: {question['question']}")
#         elif callback.data == "progress":
#             progress = get_user_progress(user_id)
#             learned_words = progress["learned_words"]
#             quiz_scores = progress["quiz_scores"]
#             words_count = len(learned_words)
#             correct_answers = sum(1 for score in quiz_scores if score["correct"])
#             total_quizzes = len(quiz_scores)
#             words_list = ", ".join([w["word"] for w in get_words() if w["id"] in learned_words]) if learned_words else "Пока нет изученных слов."
#             await callback.message.answer(
#                 f"📊 Твой прогресс:\nИзучено слов: {words_count}\nСлова: {words_list}\n"
#                 f"Правильных ответов: {correct_answers}/{total_quizzes}"
#             )
#             logger.info(f"User {user_id} viewed progress")
#         elif callback.data == "category":
#             await callback.message.answer("Выбери категорию:", reply_markup=get_category_menu())
#             await state.set_state(CategoryStates.selecting)
#             logger.info(f"User {user_id} opened category selection")
#         elif callback.data == "review":
#             progress = get_user_progress(user_id)
#             learned_words = progress["learned_words"]
#             if not learned_words:
#                 await callback.message.answer("Ты еще не изучил ни одного слова.")
#                 return
#             word_id = random.choice(learned_words)
#             word = next((w for w in get_words() if w["id"] == word_id), None)
#             if word:
#                 await callback.message.answer(
#                     f"📚 Повторяем: *{word['word']}* \nПеревод: _{word['translation']}_\nПример: {word['example']}",
#                     parse_mode="Markdown"
#                 )
#                 logger.info(f"User {user_id} reviewed word: {word['word']}")
#         elif callback.data.startswith("cat_"):
#             category = callback.data.split("_")[1]
#             update_user_progress(user_id, preferred_category=category)
#             await callback.message.answer(f"Категория изменена на: {category.capitalize()}")
#             await state.clear()
#             await callback.message.answer("Выбери действие:", reply_markup=get_main_menu())
#             logger.info(f"User {user_id} selected category: {category}")
#         elif callback.data.startswith("answer_"):
#             data = await state.get_data()
#             question = data.get("question")
#             if not question:
#                 await callback.message.answer("Ошибка: тест не найден. Попробуй начать новый тест.")
#                 return
#             selected_index = int(callback.data.split("_")[1])
#             correct_index = question["correct"]
#             is_correct = selected_index == correct_index
#             update_user_progress(user_id, quiz_score={"quiz_id": question["id"], "correct": is_correct})
#             if is_correct:
#                 await callback.message.answer("✅ Верно!")
#             else:
#                 await callback.message.answer("❌ Неправильно. Попробуй снова!")
#             await state.clear()
#             await callback.message.answer("Выбери действие:", reply_markup=get_main_menu())
#             logger.info(f"User {user_id} answered quiz {question['id']}: {'correct' if is_correct else 'incorrect'}")
#     except Exception as e:
#         logger.error(f"Error in callback_handler for user {user_id}: {e}")
#         await callback.message.answer("Произошла ошибка. Попробуй снова.")

# # Bot startup
# async def main():
#     try:
#         init_db()
#         scheduler.add_job(send_daily_word, 'interval', days=1, start_date=datetime.now())
#         scheduler.start()
#         await dp.start_polling(bot)
#     except Exception as e:
#         logger.error(f"Error starting bot: {e}")

# if __name__ == "__main__":
#     asyncio.run(main())
    



import logging
import asyncio
import random
import os
import sqlite3
import json
from datetime import datetime
from dotenv import load_dotenv
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

# Setup logging to file
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()
TOKEN = '8120786380:AAE7ZDLagVx2AFHss-YRswn6b0GQquTxnWg'
# TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    logger.error("BOT_TOKEN not found in .env file")
    raise ValueError("BOT_TOKEN is required")

# Initialize bot and dispatcher
bot = Bot(token=TOKEN)
dp = Dispatcher()
scheduler = AsyncIOScheduler()

# Database setup
def init_db():
    conn = sqlite3.connect('english_bot.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS words
                 (id INTEGER PRIMARY KEY, word TEXT, translation TEXT, example TEXT, category TEXT, difficulty TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS quizzes
                 (id INTEGER PRIMARY KEY, type TEXT, question TEXT, options TEXT, correct INTEGER, category TEXT, difficulty TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS user_progress
                 (user_id INTEGER PRIMARY KEY, learned_words TEXT, quiz_scores TEXT, preferred_category TEXT, level TEXT, last_reviewed TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS level_tests
                 (id INTEGER PRIMARY KEY, question TEXT, options TEXT, correct INTEGER, difficulty TEXT)''')
    # Insert sample data if tables are empty
    c.execute("SELECT COUNT(*) FROM words")
    if c.fetchone()[0] == 0:
        sample_words = [
            (1, "serendipity", "счастливая случайность", "Finding a good book by accident is a serendipity.", "general", "intermediate"),
            (2, "meticulous", "дотошный, тщательный", "He is very meticulous about his work.", "business", "advanced"),
            (3, "inevitable", "неизбежный", "Death is inevitable.", "general", "intermediate"),
            (4, "ephemeral", "мимолетный", "Life is ephemeral, enjoy every moment.", "general", "advanced"),
            (5, "optimize", "оптимизировать", "We need to optimize our use of the existing technology.", "business", "intermediate"),
            (6, "father", "папа", "Father is the best person in the world.", "general", "beginner"),
            (7, "apple", "яблоко", "She ate a red apple.", "general", "beginner"),
            (8, "strategy", "стратегия", "The company developed a new business strategy.", "business", "intermediate"),
            (9, "ubiquitous", "повсеместный", "Smartphones are ubiquitous nowadays.", "general", "advanced"),
        ]
        c.executemany("INSERT INTO words VALUES (?, ?, ?, ?, ?, ?)", sample_words)
    c.execute("SELECT COUNT(*) FROM quizzes")
    if c.fetchone()[0] == 0:
        sample_quizzes = [
            (1, "multiple_choice", "Как переводится слово 'serendipity'?", json.dumps(["Случайная удача", "Грусть", "Сила", "Злоба"]), 0, "general", "intermediate"),
            (2, "multiple_choice", "Что означает 'meticulous'?", json.dumps(["Случайный", "Тщательный", "Медленный", "Неожиданный"]), 1, "business", "advanced"),
            (3, "match", "Подберите перевод для слова 'ephemeral':", json.dumps(["мимолетный", "неизбежный", "тщательный", "оптимизировать"]), 0, "general", "advanced"),
            (4, "multiple_choice", "Как переводится слово 'apple'?", json.dumps(["Яблоко", "Груша", "Слива", "Вишня"]), 0, "general", "beginner"),
            (5, "multiple_choice", "Что означает 'strategy'?", json.dumps(["Цель", "Стратегия", "Тактика", "План"]), 1, "business", "intermediate"),
        ]
        c.executemany("INSERT INTO quizzes VALUES (?, ?, ?, ?, ?, ?, ?)", sample_quizzes)
    c.execute("SELECT COUNT(*) FROM level_tests")
    if c.fetchone()[0] == 0:
        sample_level_tests = [
            (1, "What is the correct form of the verb 'to be' in this sentence: She ___ happy.", json.dumps(["is", "are", "am", "be"]), 0, "beginner"),
            (2, "Choose the correct word: The manager made a ___ decision.", json.dumps(["strategic", "strategy", "strategically", "strategist"]), 0, "intermediate"),
            (3, "What does 'ubiquitous' mean?", json.dumps(["Rare", "Everywhere", "Temporary", "Complex"]), 1, "advanced"),
            (4, "Fill in the blank: I ___ to the park yesterday.", json.dumps(["go", "went", "gone", "going"]), 1, "beginner"),
            (5, "Choose the synonym for 'big':", json.dumps(["Small", "Large", "Tiny", "Short"]), 1, "beginner"),
            (6, "What does 'ameliorate' mean?", json.dumps(["Worsen", "Improve", "Ignore", "Delay"]), 1, "advanced"),
        ]
        c.executemany("INSERT INTO level_tests VALUES (?, ?, ?, ?, ?)", sample_level_tests)
    conn.commit()
    conn.close()

# Database helper functions
def get_words(category=None, difficulty=None):
    conn = sqlite3.connect('english_bot.db')
    c = conn.cursor()
    query = "SELECT * FROM words"
    params = []
    conditions = []
    if category:
        conditions.append("category = ?")
        params.append(category)
    if difficulty:
        conditions.append("difficulty = ?")
        params.append(difficulty)
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    c.execute(query, params)
    words = []
    for row in c.fetchall():
        word = {
            "id": row[0],
            "word": row[1],
            "translation": row[2],
            "example": row[3],
            "category": row[4] if len(row) > 4 else "general",
            "difficulty": row[5] if len(row) > 5 else "beginner"
        }
        words.append(word)
    conn.close()
    return words

def get_quizzes(category=None, difficulty=None):
    conn = sqlite3.connect('english_bot.db')
    c = conn.cursor()
    query = "SELECT * FROM quizzes"
    params = []
    conditions = []
    if category:
        conditions.append("category = ?")
        params.append(category)
    if difficulty:
        conditions.append("difficulty = ?")
        params.append(difficulty)
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    c.execute(query, params)
    quizzes = []
    for row in c.fetchall():
        quiz = {
            "id": row[0],
            "type": row[1],
            "question": row[2],
            "options": json.loads(row[3]) if row[3] else [],
            "correct": row[4],
            "category": row[5] if len(row) > 5 else "general",
            "difficulty": row[6] if len(row) > 6 else "beginner"
        }
        quizzes.append(quiz)
    conn.close()
    return quizzes

def get_level_test_questions():
    conn = sqlite3.connect('english_bot.db')
    c = conn.cursor()
    c.execute("SELECT * FROM level_tests")
    questions = []
    for row in c.fetchall():
        question = {
            "id": row[0],
            "question": row[1],
            "options": json.loads(row[2]) if row[2] else [],
            "correct": row[3],
            "difficulty": row[4] if len(row) > 4 else "beginner"
        }
        questions.append(question)
    conn.close()
    return questions

def get_user_progress(user_id):
    conn = sqlite3.connect('english_bot.db')
    c = conn.cursor()
    c.execute("SELECT * FROM user_progress WHERE user_id = ?", (user_id,))
    row = c.fetchone()
    if row:
        # Handle old database structure (without level and last_reviewed columns)
        progress = {
            "learned_words": json.loads(row[1]) if row[1] else [],
            "quiz_scores": json.loads(row[2]) if row[2] else [],
            "preferred_category": row[3] if len(row) > 3 and row[3] else "general",
            "level": row[4] if len(row) > 4 and row[4] else "beginner",
            "last_reviewed": json.loads(row[5]) if len(row) > 5 and row[5] else {}
        }
        # Update old records to include new columns if missing
        if len(row) < 6:
            c.execute("UPDATE user_progress SET level = ?, last_reviewed = ? WHERE user_id = ?",
                      (progress["level"], json.dumps(progress["last_reviewed"]), user_id))
            conn.commit()
    else:
        progress = {"learned_words": [], "quiz_scores": [], "preferred_category": "general", "level": "beginner", "last_reviewed": {}}
        c.execute("INSERT INTO user_progress (user_id, learned_words, quiz_scores, preferred_category, level, last_reviewed) VALUES (?, ?, ?, ?, ?, ?)",
                  (user_id, json.dumps([]), json.dumps([]), "general", "beginner", json.dumps({})))
        conn.commit()
    conn.close()
    return progress

def update_user_progress(user_id, learned_words=None, quiz_score=None, preferred_category=None, level=None, last_reviewed=None):
    conn = sqlite3.connect('english_bot.db')
    c = conn.cursor()
    progress = get_user_progress(user_id)
    if learned_words is not None:
        progress["learned_words"] = learned_words
    if quiz_score is not None:
        progress["quiz_scores"].append(quiz_score)
    if preferred_category is not None:
        progress["preferred_category"] = preferred_category
    if level is not None:
        progress["level"] = level
    if last_reviewed is not None:
        progress["last_reviewed"] = last_reviewed
    c.execute("UPDATE user_progress SET learned_words = ?, quiz_scores = ?, preferred_category = ?, level = ?, last_reviewed = ? WHERE user_id = ?",
              (json.dumps(progress["learned_words"]), json.dumps(progress["quiz_scores"]), progress["preferred_category"], progress["level"], json.dumps(progress["last_reviewed"]), user_id))
    conn.commit()
    conn.close()

# AI word suggestion with spaced repetition
def suggest_word(user_id):
    progress = get_user_progress(user_id)
    level = progress["level"]
    category = progress["preferred_category"]
    learned_words = progress["learned_words"]
    last_reviewed = progress["last_reviewed"]
    words = get_words(category=category, difficulty=level)
    # Prioritize words not reviewed recently or never learned
    unlearned_words = [w for w in words if w["id"] not in learned_words]
    review_due_words = [
        w for w in words if w["id"] in learned_words and (
            w["id"] not in last_reviewed or
            (datetime.fromisoformat(last_reviewed.get(str(w["id"]), "1970-01-01")).timestamp() <
             (datetime.now().timestamp() - 86400 * (1 if level == "beginner" else 3 if level == "intermediate" else 7))))
    ]
    available_words = unlearned_words + review_due_words
    if not available_words:
        return None
    word = random.choice(available_words)
    if word["id"] in learned_words:
        last_reviewed[str(word["id"])] = datetime.now().isoformat()
        update_user_progress(user_id, last_reviewed=last_reviewed)
    return word

# FSM states
class QuizStates(StatesGroup):
    answering = State()
class CategoryStates(StatesGroup):
    selecting = State()
class LevelTestStates(StatesGroup):
    testing = State()

# Keyboards
def get_main_menu():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📖 Слово дня", callback_data="word")],
        [InlineKeyboardButton(text="📝 Тест", callback_data="quiz")],
        [InlineKeyboardButton(text="📊 Прогресс", callback_data="progress")],
        [InlineKeyboardButton(text="🔄 Категория", callback_data="category")],
        [InlineKeyboardButton(text="📚 Повторить слова", callback_data="review")],
        [InlineKeyboardButton(text="📈 Тест уровня", callback_data="level_test")]
    ])
    return keyboard

def get_category_menu():
    categories = ["general", "business"]
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=cat.capitalize(), callback_data=f"cat_{cat}")] for cat in categories
    ])
    return keyboard

# Daily word update with spaced repetition
async def send_daily_word():
    conn = sqlite3.connect('english_bot.db')
    c = conn.cursor()
    c.execute("SELECT user_id FROM user_progress")
    user_ids = [row[0] for row in c.fetchall()]
    conn.close()
    for user_id in user_ids:
        word = suggest_word(user_id)
        if word:
            try:
                await bot.send_message(
                    user_id,
                    f"🌞 Ежедневное слово: *{word['word']}* \nПеревод: _{word['translation']}_\nПример: {word['example']}\nСложность: {word['difficulty']}",
                    parse_mode="Markdown"
                )
                logger.info(f"Sent daily word to user {user_id}: {word['word']}")
            except Exception as e:
                logger.error(f"Failed to send daily word to user {user_id}: {e}")

# Command handlers
@dp.message(Command("start"))
async def start_command(message: types.Message):
    user_id = message.from_user.id
    get_user_progress(user_id)  # Initialize user progress
    keyboard = get_main_menu()
    await message.answer("Привет! Я бот для изучения английского. Выбери действие:", reply_markup=keyboard)
    logger.info(f"User {user_id} started the bot")

# Callback handlers
@dp.callback_query()
async def callback_handler(callback: types.CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    try:
        if callback.data == "word":
            word = suggest_word(user_id)
            if not word:
                await callback.message.answer("Слова в выбранной категории и уровне не найдены.")
                return
            progress = get_user_progress(user_id)
            learned_words = progress["learned_words"]
            if word["id"] not in learned_words:
                learned_words.append(word["id"])
                update_user_progress(user_id, learned_words=learned_words)
            await callback.message.answer(
                f"✨ Слово дня: *{word['word']}* \nПеревод: _{word['translation']}_\nПример: {word['example']}\nСложность: {word['difficulty']}",
                parse_mode="Markdown"
            )
            logger.info(f"User {user_id} received word: {word['word']}")
        elif callback.data == "quiz":
            progress = get_user_progress(user_id)
            quizzes = get_quizzes(category=progress["preferred_category"], difficulty=progress["level"])
            if not quizzes:
                await callback.message.answer("Тесты в выбранной категории и уровне не найдены.")
                return
            question = random.choice(quizzes)
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text=opt, callback_data=f"answer_{i}")] for i, opt in enumerate(question["options"])
            ])
            await callback.message.answer(question["question"], reply_markup=keyboard)
            await state.set_state(QuizStates.answering)
            await state.update_data(question=question)
            logger.info(f"User {user_id} started quiz: {question['question']}")
        elif callback.data == "progress":
            progress = get_user_progress(user_id)
            learned_words = progress["learned_words"]
            quiz_scores = progress["quiz_scores"]
            words_count = len(learned_words)
            correct_answers = sum(1 for score in quiz_scores if score["correct"])
            total_quizzes = len(quiz_scores)
            words_list = ", ".join([w["word"] for w in get_words() if w["id"] in learned_words]) if learned_words else "Пока нет изученных слов."
            await callback.message.answer(
                f"📊 Твой прогресс:\nУровень: {progress['level'].capitalize()}\nКатегория: {progress['preferred_category'].capitalize()}\n"
                f"Изучено слов: {words_count}\nСлова: {words_list}\nПравильных ответов: {correct_answers}/{total_quizzes}"
            )
            logger.info(f"User {user_id} viewed progress")
        elif callback.data == "category":
            await callback.message.answer("Выбери категорию:", reply_markup=get_category_menu())
            await state.set_state(CategoryStates.selecting)
            logger.info(f"User {user_id} opened category selection")
        elif callback.data == "review":
            progress = get_user_progress(user_id)
            learned_words = progress["learned_words"]
            if not learned_words:
                await callback.message.answer("Ты еще не изучил ни одного слова.")
                return
            word = suggest_word(user_id)  # Use spaced repetition for review
            if word:
                await callback.message.answer(
                    f"📚 Повторяем: *{word['word']}* \nПеревод: _{word['translation']}_\nПример: {word['example']}\nСложность: {word['difficulty']}",
                    parse_mode="Markdown"
                )
                logger.info(f"User {user_id} reviewed word: {word['word']}")
        elif callback.data == "level_test":
            questions = get_level_test_questions()
            if not questions:
                await callback.message.answer("Тесты уровня не найдены.")
                return
            # Select 5 questions for a comprehensive test
            test_questions = random.sample(questions, min(5, len(questions)))
            await state.set_state(LevelTestStates.testing)
            await state.update_data(
                questions=test_questions,
                current_question=0,
                correct_count=0,
                total_count=0
            )
            question = test_questions[0]
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text=opt, callback_data=f"level_answer_{i}")] for i, opt in enumerate(question["options"])
            ])
            await callback.message.answer(f"📈 Тест уровня (1/{len(test_questions)}): {question['question']}", reply_markup=keyboard)
            logger.info(f"User {user_id} started level test")
        elif callback.data.startswith("cat_"):
            category = callback.data.split("_")[1]
            update_user_progress(user_id, preferred_category=category)
            await callback.message.answer(f"Категория изменена на: {category.capitalize()}")
            await state.clear()
            await callback.message.answer("Выбери действие:", reply_markup=get_main_menu())
            logger.info(f"User {user_id} selected category: {category}")
        elif callback.data.startswith("answer_"):
            data = await state.get_data()
            question = data.get("question")
            if not question:
                await callback.message.answer("Ошибка: тест не найден. Попробуй начать новый тест.")
                return
            selected_index = int(callback.data.split("_")[1])
            correct_index = question["correct"]
            is_correct = selected_index == correct_index
            update_user_progress(user_id, quiz_score={"quiz_id": question["id"], "correct": is_correct})
            if is_correct:
                await callback.message.answer("✅ Верно!")
            else:
                correct_answer = question["options"][correct_index]
                await callback.message.answer(f"❌ Неправильно. Правильный ответ: {correct_answer}")
            await state.clear()
            await callback.message.answer("Выбери действие:", reply_markup=get_main_menu())
            logger.info(f"User {user_id} answered quiz {question['id']}: {'correct' if is_correct else 'incorrect'}")
        elif callback.data.startswith("level_answer_"):
            data = await state.get_data()
            questions = data.get("questions", [])
            current_question = data.get("current_question", 0)
            correct_count = data.get("correct_count", 0)
            total_count = data.get("total_count", 0)
            if not questions or current_question >= len(questions):
                await callback.message.answer("Ошибка: тест не найден или завершен. Попробуй начать новый тест.")
                return
            question = questions[current_question]
            selected_index = int(callback.data.split("_")[1])
            is_correct = selected_index == question["correct"]
            correct_count += 1 if is_correct else 0
            total_count += 1
            if is_correct:
                await callback.message.answer("✅ Верно!")
            else:
                correct_answer = question["options"][question["correct"]]
                await callback.message.answer(f"❌ Неправильно. Правильный ответ: {correct_answer}")
            current_question += 1
            if current_question < len(questions):
                next_question = questions[current_question]
                keyboard = InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text=opt, callback_data=f"level_answer_{i}")] for i, opt in enumerate(next_question["options"])
                ])
                await callback.message.answer(f"📈 Тест уровня ({current_question + 1}/{len(questions)}): {next_question['question']}", reply_markup=keyboard)
                await state.update_data(
                    questions=questions,
                    current_question=current_question,
                    correct_count=correct_count,
                    total_count=total_count
                )
            else:
                # Calculate level based on performance
                score = correct_count / total_count if total_count > 0 else 0
                level = "beginner" if score < 0.4 else "intermediate" if score < 0.8 else "advanced"
                update_user_progress(user_id, level=level)
                await callback.message.answer(
                    f"📈 Тест завершен! Ваш результат: {correct_count}/{total_count}\nВаш уровень: {level.capitalize()}"
                )
                await state.clear()
                await callback.message.answer("Выбери действие:", reply_markup=get_main_menu())
            logger.info(f"User {user_id} answered level test question {question['id']}: {'correct' if is_correct else 'incorrect'}")
        await callback.answer()  # Acknowledge the callback
    except Exception as e:
        logger.error(f"Error in callback_handler for user {user_id}: {e}")
        await callback.message.answer("Произошла ошибка. Попробуй снова.")
        await state.clear()
        await callback.message.answer("Выбери действие:", reply_markup=get_main_menu())

# Bot startup
async def main():
    try:
        init_db()
        scheduler.add_job(send_daily_word, 'interval', days=1, start_date=datetime.now())
        scheduler.start()
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Error starting bot: {e}")

if __name__ == "__main__":
    asyncio.run(main())