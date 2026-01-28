"""
NursEnglishBot 2.0 - Enhanced English Learning Telegram Bot
Modern, feature-rich bot with SRS, CEFR levels, and comprehensive vocabulary
"""
import logging
import asyncio
import random
import os
import json
import re
from datetime import datetime, timedelta
from dotenv import load_dotenv
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, BufferedInputFile, FSInputFile
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

from db_schema import init_database, CEFR_LEVELS, CATEGORIES
from db_operations import DatabaseOperations, XP_PER_NEW_WORD, XP_PER_REVIEW, XP_PER_CORRECT_ANSWER, ACHIEVEMENT_TYPES
from db_extended import *  # Import extended methods
from keyboards import (
    get_main_menu, get_settings_menu, get_category_menu, get_level_menu,
    get_srs_quality_buttons, get_study_mode_menu, get_back_to_menu_button,
    get_training_modes_menu, get_translation_direction_menu, get_answer_options,
    get_next_training_button, get_welcome_menu, get_listening_buttons,
    get_chat_menu, get_chat_topic_menu, get_chat_controls
)
from srs import QUALITY_AGAIN, QUALITY_HARD, QUALITY_GOOD, QUALITY_EASY
from level_test_questions import (
    get_level_test_questions, get_questions_for_level, calculate_level_from_score, _get_questions_by_level
)
from messages import BotMessages
from utils import (
    create_progress_bar, format_word_card, format_review_word_card,
    escape_markdown, get_achievement_message, parse_json_field,
    format_level_test_results
)
from config import (
    DAILY_WORD_LIMIT, LEVEL_TEST_QUESTIONS_PER_LEVEL, TOTAL_LEVEL_TEST_QUESTIONS,
    FEEDBACK_DELAY_SECONDS
)
from audio_utils import generate_audio_bytes, generate_audio_file, cleanup_temp_file
from speech_to_text import transcribe_voice_message, WHISPER_AVAILABLE
from ai_chat import OllamaClient, ChatManager
from ai_chat_config import CHAT_TOPICS

# Setup logging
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
TOKEN = os.getenv("BOT_TOKEN", "8120786380:AAE7ZDLagVx2AFHss-YRswn6b0GQquTxnWg")

if not TOKEN:
    logger.error("BOT_TOKEN not found")
    raise ValueError("BOT_TOKEN is required")

# Initialize bot and dispatcher
bot = Bot(token=TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)
scheduler = AsyncIOScheduler()
db = DatabaseOperations()

# Initialize database
init_database()

# Initialize AI Chat
try:
    ollama_client = OllamaClient()
    if ollama_client.check_connection():
        chat_manager = ChatManager(ollama_client, db)
        logger.info("AI Chat initialized successfully")
    else:
        chat_manager = None
        logger.warning("Ollama not available. AI Chat will be disabled.")
except Exception as e:
    logger.error(f"Failed to initialize AI Chat: {e}")
    chat_manager = None

# FSM States
class StudyStates(StatesGroup):
    studying_word = State()
    reviewing_word = State()

class QuizStates(StatesGroup):
    answering = State()

class LevelTestStates(StatesGroup):
    testing = State()
    waiting_for_answer = State()

class TrainingStates(StatesGroup):
    translation = State()
    listening = State()
    sentence = State()

class ReviewTestStates(StatesGroup):
    testing = State()
    waiting_for_answer = State()

class GoalStates(StatesGroup):
    selecting_type = State()
    setting_target = State()
    setting_deadline = State()

class FriendStates(StatesGroup):
    entering_username = State()

class ChatStates(StatesGroup):
    chatting = State()
    selecting_topic = State()
    selecting_level = State()

# Helper functions
# Старые функции удалены - теперь используются из utils.py и messages.py

# Command handlers
@dp.message(Command("start"))
async def start_command(message: types.Message):
    """Handle /start command"""
    user_id = message.from_user.id
    username = message.from_user.username
    first_name = message.from_user.first_name
    
    # Create or update user
    db.create_or_update_user(user_id, username, first_name)
    
    # Check if user has completed level test
    has_completed_test = db.has_completed_level_test(user_id)
    
    if not has_completed_test:
        # New user - must take level test first
        welcome_text = """
🎓 *Добро пожаловать в NursEnglishBot 2.0!*

Самый продвинутый бот для изучения английского языка с:
• 🧠 Системой интервального повторения (SRS)
• 📊 Определением уровня CEFR (A1-C2)
• 📚 Расширенными карточками слов
• 🎯 Персонализированным обучением

⚠️ *Перед началом обучения необходимо определить ваш уровень английского языка.*

Пройдите тест уровня, чтобы мы могли подобрать для вас подходящие слова и упражнения!
"""
        await message.answer(welcome_text, parse_mode="Markdown", reply_markup=get_welcome_menu())
        logger.info(f"New user {user_id} - level test required")
    else:
        # Returning user - show main menu
        welcome_text = """
🎓 *Добро пожаловать обратно!*

Выберите действие из меню ниже:
"""
        await message.answer(welcome_text, parse_mode="Markdown", reply_markup=get_main_menu())
        logger.info(f"User {user_id} started the bot")

@dp.message(Command("help"))
async def help_command(message: types.Message):
    """Handle /help command"""
    await message.answer(BotMessages.HELP_TEXT, parse_mode="Markdown")

@dp.message(Command("stats"))
async def stats_command(message: types.Message):
    """Quick access to statistics"""
    user_id = message.from_user.id
    
    if not db.has_completed_level_test(user_id):
        await message.answer(
            BotMessages.ERROR_NO_LEVEL_TEST,
            parse_mode="Markdown",
            reply_markup=get_welcome_menu()
        )
        return
    
    stats = db.get_user_statistics(user_id)
    daily_count = db.get_daily_new_words_count(user_id)
    stats['daily_count'] = daily_count
    
    # Add level and XP info
    level_info = db.get_user_level_info(user_id)
    stats['level'] = level_info.get('level', 1)
    stats['total_xp'] = level_info.get('total_xp', 0)
    stats['xp_to_next'] = level_info.get('xp_to_next', 0)
    
    stats_message = BotMessages.format_stats(stats)
    await message.answer(stats_message, parse_mode="Markdown")

@dp.message(Command("leaderboard"))
async def leaderboard_command(message: types.Message):
    """Show leaderboard"""
    user_id = message.from_user.id
    
    if not db.has_completed_level_test(user_id):
        await message.answer(
            BotMessages.ERROR_NO_LEVEL_TEST,
            parse_mode="Markdown",
            reply_markup=get_welcome_menu()
        )
        return
    
    # Get leaderboard
    leaderboard = db.get_leaderboard('all_time', limit=10)
    
    if not leaderboard:
        await message.answer("📊 Рейтинг пока пуст. Будьте первым!", parse_mode="Markdown")
        return
    
    # Format leaderboard
    leaderboard_text = "🏆 *Топ-10 пользователей (все время)*\n\n"
    
    for i, user in enumerate(leaderboard, 1):
        username = user.get('username') or user.get('first_name', 'Пользователь')
        xp = user.get('total_xp', 0)
        level = user.get('user_level', 1)
        words = user.get('total_words_learned', 0)
        
        medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
        leaderboard_text += f"{medal} {username}\n"
        leaderboard_text += f"   Уровень {level} | {xp} XP | {words} слов\n\n"
    
    await message.answer(leaderboard_text, parse_mode="Markdown")

@dp.message(Command("achievements"))
async def achievements_command(message: types.Message):
    """Show user achievements"""
    user_id = message.from_user.id
    
    if not db.has_completed_level_test(user_id):
        await message.answer(
            BotMessages.ERROR_NO_LEVEL_TEST,
            parse_mode="Markdown",
            reply_markup=get_welcome_menu()
        )
        return
    
    achievements = db.get_user_achievements(user_id)
    
    if not achievements:
        await message.answer("🏆 У вас пока нет достижений. Продолжайте учиться!", parse_mode="Markdown")
        return
    
    achievements_text = "🏆 *Ваши достижения*\n\n"
    
    for ach in achievements:
        ach_name = ACHIEVEMENT_TYPES.get(ach.get('achievement_id', ''), ach.get('achievement_id', 'Неизвестно'))
        unlocked_at = ach.get('unlocked_at', '')
        achievements_text += f"✅ {ach_name}\n"
        if unlocked_at:
            achievements_text += f"   Разблокировано: {unlocked_at[:10]}\n\n"
    
    await message.answer(achievements_text, parse_mode="Markdown")

# Callback handlers
@dp.callback_query(F.data == "main_menu")
async def main_menu_callback(callback: types.CallbackQuery):
    """Return to main menu"""
    await callback.message.edit_text(
        "🏠 *Главное меню*\n\nВыберите действие:",
        parse_mode="Markdown",
        reply_markup=get_main_menu()
    )
    await callback.answer()

@dp.callback_query(F.data == "study_words")
async def study_words_callback(callback: types.CallbackQuery):
    """Study words menu - check if level test completed"""
    user_id = callback.from_user.id
    
    # Answer immediately
    await callback.answer()
    
    if not db.has_completed_level_test(user_id):
        await callback.message.edit_text(
            BotMessages.ERROR_NO_LEVEL_TEST,
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="📈 Пройти тест уровня", callback_data="level_test")]
            ])
        )
        await callback.answer("Сначала пройдите тест уровня!", show_alert=True)
        return
    
    await callback.message.edit_text(
        BotMessages.STUDY_MODE_INSTRUCTION,
        parse_mode="Markdown",
        reply_markup=get_study_mode_menu()
    )

@dp.callback_query(F.data == "study_new")
async def study_new_callback(callback: types.CallbackQuery, state: FSMContext):
    """Start studying new words - check if level test completed"""
    user_id = callback.from_user.id
    
    # Answer immediately to show button was clicked
    await callback.answer()
    
    logger.info(f"[STUDY_NEW] User {user_id} пытается учить новые слова")
    
    if not db.has_completed_level_test(user_id):
        logger.info(f"[STUDY_NEW] User {user_id} не прошел тест уровня")
        await callback.message.edit_text(
            BotMessages.ERROR_NO_LEVEL_TEST,
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="📈 Пройти тест уровня", callback_data="level_test")]
            ])
        )
        await callback.answer("Сначала пройдите тест уровня!", show_alert=True)
        return
    
    # Check daily limit - счетчик автоматически сбрасывается каждый день
    daily_count = db.get_daily_new_words_count(user_id)
    logger.info(f"[STUDY_NEW] User {user_id} daily new words count: {daily_count}/{DAILY_WORD_LIMIT}")
    
    if daily_count >= DAILY_WORD_LIMIT:
        logger.info(f"[STUDY_NEW] User {user_id} достиг дневного лимита")
        await callback.message.edit_text(
            BotMessages.error_daily_limit(daily_count, DAILY_WORD_LIMIT),
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_button()
        )
        await callback.answer("Лимит достигнут. Завтра можно продолжить! ✅", show_alert=True)
        return
    
    # Get new words for user
    new_words = db.get_new_words_for_user(user_id, limit=1, daily_limit=DAILY_WORD_LIMIT)
    
    if not new_words:
        logger.warning(f"[STUDY_NEW] User {user_id} не получил новых слов. daily_count={daily_count}, limit={DAILY_WORD_LIMIT}")
        if daily_count >= DAILY_WORD_LIMIT:
            logger.info(f"[STUDY_NEW] User {user_id} достиг дневного лимита")
            await callback.message.edit_text(
                BotMessages.error_daily_limit(daily_count, DAILY_WORD_LIMIT),
                parse_mode="Markdown",
                reply_markup=get_back_to_menu_button()
            )
            await callback.answer("Лимит достигнут. Завтра можно продолжить! ✅", show_alert=True)
        else:
            # Нет новых слов на уровне пользователя - диагностика
            user = db.get_user(user_id)
            user_level = user.get('current_level', 'A1') if user else 'A1'
            category = user.get('preferred_category') if user else None
            
            logger.info(f"[STUDY_NEW] User {user_id} диагностика: level={user_level}, category={category}")
            
            # Проверим, есть ли вообще слова на этом уровне
            all_words = db.get_vocabulary(category=category if category else None)
            level_words = [w for w in all_words if w.get('cefr_level', 'A1') == user_level]
            
            # Проверим изученные слова
            progress_list = db.get_user_word_progress(user_id)
            learned_word_ids = [p["word_id"] for p in progress_list]
            learned_count = len([w for w in level_words if w["id"] in learned_word_ids])
            
            logger.info(f"[STUDY_NEW] User {user_id} статистика: level_words={len(level_words)}, learned={learned_count}, remaining={len(level_words) - learned_count}")
            
            # Формируем детальное сообщение
            if not level_words:
                error_msg = f"""
❌ *Нет слов на вашем уровне!*

Ваш текущий уровень: *{user_level}*

💡 *Что можно сделать:*
• ⚙️ Измените уровень в настройках
• 📂 Измените категорию в настройках
• 📈 Пройдите тест уровня заново
"""
            elif learned_count >= len(level_words):
                error_msg = f"""
✅ *Вы изучили все слова на вашем уровне!*

Ваш уровень: *{user_level}*
Изучено: *{learned_count}/{len(level_words)}* слов

💡 *Что можно сделать:*
• ⚙️ Повысьте уровень в настройках
• 📂 Выберите другую категорию
• 🔄 Повторите изученные слова
• 📝 Пройдите тест уровня заново
"""
            else:
                error_msg = BotMessages.ERROR_NO_WORDS
                error_msg += f"\n\n📊 *Статистика:*"
                error_msg += f"\n• Уровень: {user_level}"
                error_msg += f"\n• Доступно слов: {len(level_words)}"
                error_msg += f"\n• Изучено: {learned_count}"
                error_msg += f"\n• Осталось: {len(level_words) - learned_count}"
                error_msg += f"\n• Сегодня изучено: {daily_count}/20"
            
            await callback.message.edit_text(
                error_msg,
                parse_mode="Markdown",
                reply_markup=get_back_to_menu_button()
            )
            await callback.answer("Нет доступных слов", show_alert=True)
        return
    
    word = new_words[0]
    
    # Format word card with progress
    remaining_today = DAILY_WORD_LIMIT - daily_count
    word_card = format_word_card(word, daily_count, DAILY_WORD_LIMIT, show_progress=True)
    
    # Add daily progress reminder
    if remaining_today > 0:
        word_card += f"\n\n💡 *Сегодня:* {daily_count}/{DAILY_WORD_LIMIT} новых слов (осталось {remaining_today})"
        word_card += f"\n📅 Лимит автоматически сбросится завтра в 00:00!"
    else:
        word_card += f"\n\n💡 *Сегодня:* {daily_count}/{DAILY_WORD_LIMIT} новых слов"
    
    word_card += "\n━━━━━━━━━━━━━━━━━━━━\n"
    word_card += BotMessages.SRS_INSTRUCTION
    await state.set_state(StudyStates.studying_word)
    await state.update_data(word_id=word["id"], word=word, is_new_word=True)
    
    # Word card already formatted above with progress
    await callback.message.edit_text(
        word_card,
        parse_mode="Markdown",
        reply_markup=get_srs_quality_buttons(word_id=word["id"])
    )
    
    # Check for achievements
    stats = db.get_user_statistics(user_id)
    achievement = get_achievement_message(
        stats.get('learned_words', 0),
        stats.get('streak', 0),
        daily_count >= DAILY_WORD_LIMIT
    )
    if achievement:
        await asyncio.sleep(1)
        await callback.message.answer(achievement)

@dp.callback_query(F.data == "study_review")
async def study_review_callback(callback: types.CallbackQuery, state: FSMContext):
    """Start reviewing words - check if level test completed"""
    user_id = callback.from_user.id
    
    # Answer immediately
    await callback.answer()
    
    if not db.has_completed_level_test(user_id):
        await callback.message.edit_text(
            BotMessages.ERROR_NO_LEVEL_TEST,
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="📈 Пройти тест уровня", callback_data="level_test")]
            ])
        )
        await callback.answer("Сначала пройдите тест уровня!", show_alert=True)
        return
    
    # Get words for review
    review_words = db.get_words_for_review(user_id, limit=1)
    
    if not review_words:
        await callback.message.edit_text(
            "✅ Нет слов для повторения!\n\nВсе слова изучены. Попробуйте изучить новые слова.",
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_button()
        )
        return
    
    word = review_words[0]
    
    # Format review word card
    word_card = format_review_word_card(word)
    word_card += "\n━━━━━━━━━━━━━━━━━━━━\n"
    word_card += BotMessages.SRS_INSTRUCTION
    
    await state.set_state(StudyStates.reviewing_word)
    await state.update_data(word_id=word["id"], word=word, is_new_word=False)
    
    await callback.message.edit_text(
        word_card,
        parse_mode="Markdown",
        reply_markup=get_srs_quality_buttons(word_id=word["id"])
    )

@dp.callback_query(F.data.startswith("quality_"))
async def quality_callback(callback: types.CallbackQuery, state: FSMContext):
    """Handle SRS quality rating"""
    user_id = callback.from_user.id
    
    # Answer immediately to show button was clicked
    await callback.answer()
    
    data_parts = callback.data.split("_")
    quality = int(data_parts[1])
    
    # Try to get word_id from callback_data (new format: quality_X_wordid)
    word_id = None
    if len(data_parts) >= 3:
        try:
            word_id = int(data_parts[2])
        except (ValueError, IndexError):
            pass
    
    # Fallback: try to get from state
    data = await state.get_data()
    if not word_id:
        word_id = data.get("word_id")
    word = data.get("word")
    is_new_word = data.get("is_new_word", False)
    
    # If still no word_id, try to get word from database using message text (fast lookup)
    if not word_id:
        # Try to extract word from message text as last resort
        message_text = callback.message.text or callback.message.caption or ""
        # Look for word pattern in message (e.g., "📖 *word*")
        word_match = re.search(r'\*\*?([A-Za-z]+)\*\*?', message_text)
        if word_match:
            word_text = word_match.group(1)
            # Fast lookup by word text instead of loading all vocabulary
            word_obj = db.get_word_by_text(word_text)
            if word_obj:
                word_id = word_obj.get('id')
                word = word_obj
    
    if not word_id:
        await callback.message.edit_text(
            "⚠️ *Ошибка*\n\nНе удалось найти слово. Пожалуйста, начните изучение заново.",
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_button()
        )
        await callback.answer("Ошибка: слово не найдено. Пожалуйста, начните изучение заново.", show_alert=True)
        await state.clear()
        return
    
    # If word not in state but we have word_id, get word from database
    if not word:
        word = db.get_word_by_id(word_id)
        if not word:
            await callback.answer("Ошибка: слово не найдено в базе данных", show_alert=True)
            await state.clear()
            return
        # Try to determine if it's a new word by checking progress
        progress = db.get_user_word_progress(user_id, word_id)
        is_new_word = not progress or not progress[0].get('is_learned', False) if progress else True
    
    # Update word progress using SRS
    db.update_word_progress(user_id, word_id, quality)
    
    # Calculate and add XP
    xp_earned = 0
    if is_new_word:
        xp_earned += XP_PER_NEW_WORD
        db.increment_daily_new_words(user_id, 1)
        daily_count = db.get_daily_new_words_count(user_id)
        remaining = 20 - daily_count
        progress_info = f"\n\n📊 *Прогресс сегодня:* {daily_count}/20 новых слов"
        if remaining > 0:
            progress_info += f" (осталось {remaining})"
        else:
            progress_info += " ✅ Лимит достигнут!"
    else:
        xp_earned += XP_PER_REVIEW
        progress_info = ""
    
    if quality >= QUALITY_GOOD:
        xp_earned += XP_PER_CORRECT_ANSWER
    
    # Add XP and check for level up
    level_info = db.add_xp(user_id, xp_earned, "word_study")
    
    # Update goal progress
    if is_new_word:
        db.update_goal_progress(user_id, 'daily_words', 1)
        db.update_goal_progress(user_id, 'total_words', 1)
    
    # Check achievements
    newly_unlocked = db.check_achievements(user_id)
    
    # Add XP info to progress
    if xp_earned > 0:
        progress_info += f"\n\n⭐ *Опыт:* +{xp_earned} XP"
        if level_info and level_info.get('level_up'):
            progress_info += f"\n🎉 *Повышение уровня!* Уровень {level_info['old_level']} → {level_info['new_level']}"
    
    # Show achievements if any unlocked
    achievement_messages = []
    if newly_unlocked:
        for ach in newly_unlocked:
            achievement_messages.append(f"🏆 *Достижение разблокировано:* {ach.get('name', 'Достижение')}!")
    
    # Quality messages
    quality_messages = {
        0: "❌ Не расстраивайтесь! Повторите это слово позже.",
        1: "😓 Хорошо, что вспомнили! Продолжайте практиковаться.",
        2: "✅ Отлично! Вы хорошо знаете это слово!",
        3: "🎯 Превосходно! Это слово вам легко дается!"
    }
    
    # Show brief feedback
    await callback.answer(quality_messages[quality])
    
    # Try to get next word based on what user was studying
    next_word = None
    if is_new_word:
        # Get next new word
        new_words = db.get_new_words_for_user(user_id, limit=1, daily_limit=DAILY_WORD_LIMIT)
        if new_words:
            next_word = new_words[0]
    else:
        # Get next word for review
        review_words = db.get_words_for_review(user_id, limit=1)
        if review_words:
            next_word = review_words[0]
    
    # If we have next word, show it; otherwise show final message
    if next_word:
        # Show next word
        if is_new_word:
            daily_count = db.get_daily_new_words_count(user_id)
            remaining_today = DAILY_WORD_LIMIT - daily_count
            word_card = format_word_card(next_word, daily_count, DAILY_WORD_LIMIT, show_progress=True)
            
            if remaining_today > 0:
                word_card += f"\n\n💡 *Сегодня:* {daily_count}/{DAILY_WORD_LIMIT} новых слов (осталось {remaining_today})"
            else:
                word_card += f"\n\n💡 *Сегодня:* {daily_count}/{DAILY_WORD_LIMIT} новых слов"
        else:
            word_card = format_review_word_card(next_word)
        
        word_card += "\n━━━━━━━━━━━━━━━━━━━━\n"
        word_card += BotMessages.SRS_INSTRUCTION
        
        await state.set_state(StudyStates.studying_word if is_new_word else StudyStates.reviewing_word)
        await state.update_data(word_id=next_word["id"], word=next_word, is_new_word=is_new_word)
        
        await callback.message.edit_text(
            word_card,
            parse_mode="Markdown",
            reply_markup=get_srs_quality_buttons(word_id=next_word["id"])
        )
    else:
        # No more words - show final message
        word_card = format_word_card(word, show_progress=False)
        final_message = f"{quality_messages[quality]}\n\n{progress_info}\n\n{word_card}"
        
        await callback.message.edit_text(
            final_message,
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_button()
        )
        
        # Check for achievements
        stats = db.get_user_statistics(user_id)
        achievement = get_achievement_message(
            stats.get('learned_words', 0),
            stats.get('streak', 0),
            False
        )
        if achievement:
            await asyncio.sleep(1)
            await callback.message.answer(achievement)
        
        await state.clear()

@dp.callback_query(F.data == "review_words")
async def review_words_callback(callback: types.CallbackQuery, state: FSMContext):
    """Review words"""
    await study_review_callback(callback, state)

@dp.callback_query(F.data == "review_test")
async def review_test_callback(callback: types.CallbackQuery, state: FSMContext):
    """Start review test with learned words"""
    user_id = callback.from_user.id
    
    if not db.has_completed_level_test(user_id):
        await callback.answer("Сначала пройдите тест уровня!", show_alert=True)
        await callback.message.edit_text(
            BotMessages.ERROR_NO_LEVEL_TEST,
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="📈 Пройти тест уровня", callback_data="level_test")]
            ])
        )
        return
    
    # Get learned words for testing
    learned_words = db.get_learned_words_for_test(user_id, limit=10)
    
    if not learned_words:
        await callback.message.edit_text(
            BotMessages.ERROR_NO_LEARNED_WORDS,
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_button()
        )
        await callback.answer()
        return
    
    # Start test with first question
    await state.set_state(ReviewTestStates.testing)
    await state.update_data(
        words=learned_words,
        current_index=0,
        correct_count=0,
        total_count=len(learned_words)
    )
    
    # Show first question
    await show_review_test_question(callback, state)
    await callback.answer()

async def show_review_test_question(callback: types.CallbackQuery, state: FSMContext):
    """Show review test question"""
    data = await state.get_data()
    words = data.get('words', [])
    current_index = data.get('current_index', 0)
    
    if not words:
        await callback.message.edit_text(
            "❌ Ошибка: слова не найдены",
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_button()
        )
        await state.clear()
        return
    
    if current_index >= len(words):
        # Test completed
        correct_count = data.get('correct_count', 0)
        total_count = data.get('total_count', len(words))
        percentage = (correct_count / total_count * 100) if total_count > 0 else 0
        
        result_text = f"✅ *Тест завершен!*\n\n"
        result_text += f"📊 Результаты:\n"
        result_text += f"• Правильно: {correct_count}/{total_count}\n"
        result_text += f"• Процент: {percentage:.1f}%\n\n"
        
        if percentage >= 80:
            result_text += "🎉 Отлично! Вы хорошо знаете эти слова!"
        elif percentage >= 60:
            result_text += "👍 Хорошо! Продолжайте практиковаться!"
        else:
            result_text += "💪 Не расстраивайтесь! Повторите слова еще раз."
        
        await callback.message.edit_text(
            result_text,
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_button()
        )
        await state.clear()
        return
    
    word = words[current_index]
    translations = word.get('translations', {})
    if isinstance(translations, str):
        translations = json.loads(translations)
    translation_ru = translations.get('ru', '')
    
    if not translation_ru:
        logger.warning(f"Word {word.get('id')} has no Russian translation")
        # Skip to next word
        await state.update_data(current_index=current_index + 1)
        await show_review_test_question(callback, state)
        return
    
    # Create question: show English word, ask for Russian translation
    question_text = escape_markdown(f"Как переводится слово:\n\n📖 *{word['word']}*")
    
    # Generate answer options (3 wrong + 1 correct)
    all_words = db.get_vocabulary()
    wrong_translations = []
    for w in all_words:
        if w['id'] != word['id']:
            w_translations = w.get('translations', {})
            if isinstance(w_translations, str):
                w_translations = json.loads(w_translations)
            w_ru = w_translations.get('ru', '')
            if w_ru and w_ru not in wrong_translations and w_ru != translation_ru:
                wrong_translations.append(w_ru)
                if len(wrong_translations) >= 3:
                    break
    
    # Ensure we have at least 2 options (correct + at least 1 wrong)
    if len(wrong_translations) < 1:
        wrong_translations = ["неизвестно", "другое", "нет перевода"]
    
    # Create options
    options = [translation_ru] + wrong_translations[:3]
    random.shuffle(options)
    correct_index = options.index(translation_ru)
    
    # Store correct answer
    await state.update_data(
        current_word_id=word['id'],
        correct_index=correct_index,
        current_word=word
    )
    
    # Create keyboard with options
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=opt, callback_data=f"review_test_answer_{current_index}_{i}_{correct_index}")]
        for i, opt in enumerate(options)
    ])
    
    await callback.message.edit_text(
        f"{question_text}\n\nВопрос {current_index + 1}/{len(words)}",
        parse_mode="Markdown",
        reply_markup=keyboard
    )

@dp.callback_query(F.data.startswith("review_test_answer_"))
async def review_test_answer_callback(callback: types.CallbackQuery, state: FSMContext):
    """Handle review test answer"""
    user_id = callback.from_user.id
    data_parts = callback.data.split("_")
    
    # Validate callback data format
    if len(data_parts) < 6:
        await callback.answer("Ошибка: неверный формат данных", show_alert=True)
        logger.error(f"Invalid callback_data format: {callback.data}")
        return
    
    try:
        question_index = int(data_parts[3])
        selected_index = int(data_parts[4])
        correct_index = int(data_parts[5])
    except (ValueError, IndexError) as e:
        await callback.answer("Ошибка: неверные данные", show_alert=True)
        logger.error(f"Error parsing callback_data: {e}, data: {callback.data}")
        return
    
    data = await state.get_data()
    words = data.get('words', [])
    current_index = data.get('current_index', 0)
    correct_count = data.get('correct_count', 0)
    word = data.get('current_word', {})
    
    # Validate data
    if not words:
        await callback.answer("Ошибка: слова не найдены", show_alert=True)
        return
    
    if not word:
        await callback.answer("Ошибка: слово не найдено", show_alert=True)
        return
    
    # Check if question_index matches current_index (prevent old clicks)
    if question_index != current_index:
        await callback.answer("Этот вопрос уже пройден", show_alert=True)
        return
    
    is_correct = selected_index == correct_index
    
    # Answer callback immediately
    await callback.answer("Правильно!" if is_correct else "Неправильно")
    
    if is_correct:
        correct_count += 1
        # Update word progress with good quality
        db.update_word_progress(user_id, word['id'], QUALITY_GOOD)
    
    await state.update_data(
        correct_count=correct_count,
        current_index=current_index + 1
    )
    
    # Show feedback
    translations = word.get('translations', {})
    if isinstance(translations, str):
        translations = json.loads(translations)
    translation_ru = translations.get('ru', '')
    
    feedback = f"{'✅ Правильно!' if is_correct else '❌ Неправильно'}\n\n"
    feedback += f"📖 {word['word']} = {translation_ru}\n"
    
    if word.get('transcription'):
        feedback += f"🔊 {word['transcription']}\n"
    
    # Show example if available
    examples = word.get('examples', [])
    if examples and isinstance(examples, str):
        examples = json.loads(examples)
    if examples and len(examples) > 0:
        example = examples[0]
        feedback += f"\n💬 Пример:\n{example.get('en', '')}\n{example.get('ru', '')}"
    
    # Wait a moment to show feedback, then show next question
    await callback.message.edit_text(
        escape_markdown(feedback),
        parse_mode="Markdown"
    )
    
    await asyncio.sleep(2)
    
    # Show next question
    await show_review_test_question(callback, state)

@dp.callback_query(F.data == "word_of_day")
async def word_of_day_callback(callback: types.CallbackQuery):
    """Word of the day - check if level test completed"""
    user_id = callback.from_user.id
    
    if not db.has_completed_level_test(user_id):
        await callback.answer("Сначала пройдите тест уровня!", show_alert=True)
        await callback.message.edit_text(
            "⚠️ *Сначала пройдите тест уровня!*\n\nПройдите тест, чтобы получать слово дня.",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="📈 Пройти тест уровня", callback_data="level_test")]
            ])
        )
        return
    
    # Get new word or word for review
    new_words = db.get_new_words_for_user(user_id, limit=1)
    if new_words:
        word = new_words[0]
    else:
        review_words = db.get_words_for_review(user_id, limit=1)
        if review_words:
            word = review_words[0]
        else:
            await callback.message.edit_text(
                "✅ Вы изучили все слова!\n\nПопробуйте изменить уровень или категорию в настройках.",
                parse_mode="Markdown",
                reply_markup=get_back_to_menu_button()
            )
            await callback.answer()
            return
    
    word_card = format_word_card(word, show_progress=False)
    word_card = f"🌞 *Слово дня*\n\n{word_card}"
    
    await callback.message.edit_text(
        word_card,
        parse_mode="Markdown",
        reply_markup=get_back_to_menu_button()
    )
    await callback.answer()

@dp.callback_query(F.data == "progress")
async def progress_callback(callback: types.CallbackQuery):
    """Show user progress"""
    user_id = callback.from_user.id
    
    if not db.has_completed_level_test(user_id):
        await callback.message.edit_text(
            BotMessages.ERROR_NO_LEVEL_TEST,
            parse_mode="Markdown",
            reply_markup=get_welcome_menu()
        )
        await callback.answer()
        return
    
    stats = db.get_user_statistics(user_id)
    daily_count = db.get_daily_new_words_count(user_id)
    stats['daily_count'] = daily_count
    
    # Add level and XP info
    level_info = db.get_user_level_info(user_id)
    stats['level'] = level_info.get('level', 1)
    stats['total_xp'] = level_info.get('total_xp', 0)
    stats['xp_to_next'] = level_info.get('xp_to_next', 0)
    
    stats_message = BotMessages.format_stats(stats)
    
    await callback.message.edit_text(
        stats_message,
        parse_mode="Markdown",
        reply_markup=get_back_to_menu_button()
    )
    await callback.answer()

@dp.callback_query(F.data == "achievements")
async def achievements_callback(callback: types.CallbackQuery):
    """Show user achievements"""
    user_id = callback.from_user.id
    
    if not db.has_completed_level_test(user_id):
        await callback.message.edit_text(
            BotMessages.ERROR_NO_LEVEL_TEST,
            parse_mode="Markdown",
            reply_markup=get_welcome_menu()
        )
        await callback.answer()
        return
    
    achievements = db.get_user_achievements(user_id)
    
    if not achievements:
        await callback.message.edit_text(
            "🏆 *У вас пока нет достижений*\n\nПродолжайте учиться, чтобы разблокировать достижения!",
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_button()
        )
        await callback.answer()
        return
    
    achievements_text = "🏆 *Ваши достижения*\n\n"
    
    for ach in achievements:
        ach_name = ACHIEVEMENT_TYPES.get(ach.get('achievement_id', ''), ach.get('achievement_id', 'Неизвестно'))
        unlocked_at = ach.get('unlocked_at', '')
        achievements_text += f"✅ *{ach_name}*\n"
        if unlocked_at:
            try:
                date_obj = datetime.fromisoformat(unlocked_at.replace('Z', '+00:00'))
                achievements_text += f"   Разблокировано: {date_obj.strftime('%d.%m.%Y')}\n\n"
            except:
                achievements_text += f"   Разблокировано: {unlocked_at[:10]}\n\n"
    
    await callback.message.edit_text(
        achievements_text,
        parse_mode="Markdown",
        reply_markup=get_back_to_menu_button()
    )
    await callback.answer()

@dp.callback_query(F.data == "leaderboard")
async def leaderboard_callback(callback: types.CallbackQuery):
    """Show leaderboard"""
    user_id = callback.from_user.id
    
    if not db.has_completed_level_test(user_id):
        await callback.message.edit_text(
            BotMessages.ERROR_NO_LEVEL_TEST,
            parse_mode="Markdown",
            reply_markup=get_welcome_menu()
        )
        await callback.answer()
        return
    
    # Get leaderboard
    leaderboard = db.get_leaderboard('all_time', limit=10)
    
    if not leaderboard:
        await callback.message.edit_text(
            "📊 *Рейтинг пока пуст*\n\nБудьте первым в рейтинге!",
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_button()
        )
        await callback.answer()
        return
    
    # Format leaderboard
    leaderboard_text = "🏆 *Топ-10 пользователей (все время)*\n\n"
    
    for i, user in enumerate(leaderboard, 1):
        username = user.get('username') or user.get('first_name', 'Пользователь')
        xp = user.get('total_xp', 0)
        level = user.get('user_level', 1)
        words = user.get('total_words_learned', 0)
        
        medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
        leaderboard_text += f"{medal} *{username}*\n"
        leaderboard_text += f"   Уровень {level} | {xp} XP | {words} слов\n\n"
    
    # Find user's position
    user_level_info = db.get_user_level_info(user_id)
    user_stats = db.get_user_statistics(user_id)
    user_xp = user_level_info.get('total_xp', 0)
    
    # Calculate user's rank
    user_rank = None
    for i, user in enumerate(leaderboard, 1):
        if user.get('user_id') == user_id:
            user_rank = i
            break
    
    if user_rank:
        leaderboard_text += f"\n━━━━━━━━━━━━━━━━━━━━\n"
        leaderboard_text += f"📍 *Ваша позиция:* #{user_rank}\n"
        leaderboard_text += f"Уровень {user_level_info.get('level', 1)} | {user_xp} XP"
    else:
        leaderboard_text += f"\n━━━━━━━━━━━━━━━━━━━━\n"
        leaderboard_text += f"📍 *Ваша позиция:* вне топ-10\n"
        leaderboard_text += f"Уровень {user_level_info.get('level', 1)} | {user_xp} XP"
    
    await callback.message.edit_text(
        leaderboard_text,
        parse_mode="Markdown",
        reply_markup=get_back_to_menu_button()
    )
    await callback.answer()

@dp.callback_query(F.data == "settings")
async def settings_callback(callback: types.CallbackQuery):
    """Settings menu"""
    user_id = callback.from_user.id
    user = db.get_user(user_id)
    
    if user:
        level_name = CEFR_LEVELS.get(user.get('current_level', 'A1'), 'Beginner')
        level_info = db.get_user_level_info(user_id)
        settings_text = f"""
⚙️ *Настройки*

📊 Текущий уровень CEFR: {user.get('current_level', 'A1')} ({level_name})
⭐ Уровень пользователя: {level_info.get('level', 1)}
📂 Текущая категория: {user.get('preferred_category', 'general').capitalize()}

Выберите, что хотите изменить:
"""
    else:
        settings_text = "⚙️ *Настройки*\n\nВыберите параметр для изменения:"
    
    await callback.message.edit_text(
        settings_text,
        parse_mode="Markdown",
        reply_markup=get_settings_menu()
    )
    await callback.answer()

# ========== AI Chat ==========
@dp.callback_query(F.data == "ai_chat")
async def ai_chat_callback(callback: types.CallbackQuery):
    """AI Chat menu"""
    user_id = callback.from_user.id
    
    if not db.has_completed_level_test(user_id):
        await callback.message.edit_text(
            "⚠️ Сначала пройдите тест уровня, чтобы начать использовать ИИ-чат.",
            reply_markup=get_back_to_menu_button()
        )
        await callback.answer()
        return
    
    if chat_manager is None:
        await callback.message.edit_text(
            "⚠️ ИИ-чат временно недоступен. Убедитесь, что Ollama запущен и настроен.",
            reply_markup=get_back_to_menu_button()
        )
        await callback.answer()
        return
    
    user = db.get_user(user_id)
    level = user.get('current_level', 'A1')
    
    text = f"🤖 *ИИ Чат для практики английского*\n\n"
    text += f"Ваш уровень: *{level}*\n\n"
    text += "Практикуйте разговорный английский с ИИ-помощником!\n"
    text += "ИИ адаптируется под ваш уровень и поможет исправить ошибки.\n\n"
    text += "Выберите действие:"
    
    await callback.message.edit_text(
        text,
        parse_mode="Markdown",
        reply_markup=get_chat_menu()
    )
    await callback.answer()

@dp.callback_query(F.data == "start_chat")
async def start_chat_callback(callback: types.CallbackQuery, state: FSMContext):
    """Start AI chat"""
    user_id = callback.from_user.id
    
    # Answer immediately
    await callback.answer()
    
    if chat_manager is None:
        await callback.message.edit_text(
            "⚠️ ИИ-чат временно недоступен. Убедитесь, что Ollama запущен.",
            reply_markup=get_back_to_menu_button()
        )
        return
    
    user = db.get_user(user_id)
    level = user.get('current_level', 'A1')
    topic = "general"
    
    await state.update_data(chat_level=level, chat_topic=topic)
    await state.set_state(ChatStates.chatting)
    
    logger.info(f"[CHAT] User {user_id} started chat - level: {level}, topic: {topic}")
    
    # Generate welcome message
    welcome_text = f"👋 Привет! Давайте поговорим на английском!\n\n"
    welcome_text += f"Ваш уровень: *{level}*\n"
    welcome_text += f"Тема: *{CHAT_TOPICS.get(topic, 'Общие темы')}*\n\n"
    welcome_text += "Напишите или отправьте голосовое сообщение на английском, и я отвечу!\n"
    welcome_text += "Я помогу исправить ошибки и улучшить ваш английский."
    
    await callback.message.edit_text(
        welcome_text,
        parse_mode="Markdown",
        reply_markup=get_chat_controls()
    )

@dp.callback_query(F.data == "select_chat_topic")
async def select_chat_topic_callback(callback: types.CallbackQuery, state: FSMContext):
    """Select chat topic"""
    await state.set_state(ChatStates.selecting_topic)
    
    text = "📝 Выберите тему для разговора:"
    await callback.message.edit_text(
        text,
        reply_markup=get_chat_topic_menu()
    )
    await callback.answer()

@dp.callback_query(F.data.startswith("chat_topic_"))
async def chat_topic_selected_callback(callback: types.CallbackQuery, state: FSMContext):
    """Chat topic selected"""
    topic = callback.data.replace("chat_topic_", "")
    user_id = callback.from_user.id
    
    user = db.get_user(user_id)
    level = user.get('current_level', 'A1')
    
    await state.update_data(chat_level=level, chat_topic=topic)
    await state.set_state(ChatStates.chatting)
    
    topic_name = CHAT_TOPICS.get(topic, 'Общие темы')
    text = f"✅ Тема выбрана: *{topic_name}*\n\n"
    text += f"Ваш уровень: *{level}*\n\n"
    text += "Напишите что-нибудь на английском, чтобы начать разговор!"
    
    await callback.message.edit_text(
        text,
        parse_mode="Markdown",
        reply_markup=get_chat_controls()
    )
    await callback.answer()

@dp.callback_query(F.data == "end_chat")
async def end_chat_callback(callback: types.CallbackQuery, state: FSMContext):
    """End AI chat"""
    await state.clear()
    
    stats = db.get_chat_statistics(callback.from_user.id)
    text = "✅ Чат завершен!\n\n"
    text += f"📊 Статистика:\n"
    text += f"Всего сообщений: {stats.get('total_messages', 0)}\n"
    text += f"Обнаружено ошибок: {stats.get('total_errors', 0)}\n"
    
    await callback.message.edit_text(
        text,
        reply_markup=get_back_to_menu_button()
    )
    await callback.answer()

@dp.message(ChatStates.chatting)
async def chat_message_handler(message: types.Message, state: FSMContext):
    """Handle chat messages (text and voice)"""
    user_id = message.from_user.id
    
    logger.info(f"[CHAT] User {user_id} sent message in chat state")
    
    if chat_manager is None:
        logger.warning(f"[CHAT] chat_manager is None for user {user_id}")
        await message.answer("ИИ-чат временно недоступен.")
        return
    
    data = await state.get_data()
    level = data.get('chat_level', 'A1')
    topic = data.get('chat_topic', 'general')
    
    logger.info(f"[CHAT] User {user_id} - level: {level}, topic: {topic}")
    
    # Handle voice messages
    user_message = None
    if message.voice:
        await bot.send_chat_action(chat_id=message.chat.id, action="typing")
        
        try:
            # Get voice file
            file_info = await bot.get_file(message.voice.file_id)
            file_path = file_info.file_path
            
            # Download voice file
            voice_file = await bot.download_file(file_path)
            voice_data = voice_file.read()  # read() is synchronous, not async
            
            # Transcribe voice message to text
            if WHISPER_AVAILABLE:
                # Уведомляем пользователя о распознавании
                status_msg = await message.answer("🎤 Распознаю речь...", reply_markup=get_chat_controls())
                
                # Распознаем речь
                user_message = transcribe_voice_message(voice_data, language='en')
                
                if user_message:
                    logger.info(f"[CHAT] User {user_id} voice transcribed: {user_message[:50]}...")
                    
                    # Удаляем сообщение о статусе
                    try:
                        await status_msg.delete()
                    except:
                        pass
                    
                    # Показываем распознанный текст пользователю
                    await message.answer(
                        f"🎤 *Распознано:*\n{escape_markdown(user_message)}",
                        parse_mode="Markdown",
                        reply_markup=get_chat_controls()
                    )
                    
                    # Продолжаем обработку как обычное текстовое сообщение
                else:
                    await message.answer(
                        "❌ Не удалось распознать речь. Попробуйте еще раз или отправьте текстом.",
                        reply_markup=get_chat_controls()
                    )
                    return
            else:
                await message.answer(
                    "🎤 *Голосовое сообщение получено*\n\n"
                    "⚠️ Распознавание речи не настроено.\n\n"
                    "Установите библиотеку Whisper: `pip install openai-whisper`\n\n"
                    "Пожалуйста, отправьте ваше сообщение текстом.",
                    parse_mode="Markdown",
                    reply_markup=get_chat_controls()
                )
                return
                
        except Exception as e:
            logger.error(f"Error processing voice message: {e}", exc_info=True)
            await message.answer(
                "❌ Ошибка при обработке голосового сообщения. Попробуйте отправить текстом.",
                reply_markup=get_chat_controls()
            )
            return
    
    # Handle text messages (или распознанный текст из голосового сообщения)
    if not user_message:
        user_message = message.text
    
    if not user_message:
        logger.info(f"[CHAT] User {user_id} sent non-text message")
        await message.answer(
            "Пожалуйста, отправьте текстовое или голосовое сообщение на английском языке.",
            reply_markup=get_chat_controls()
        )
        return
    
    logger.info(f"[CHAT] User {user_id} message: {user_message[:50]}...")
    
    # Show typing indicator
    await bot.send_chat_action(chat_id=message.chat.id, action="typing")
    
    # Generate response
    try:
        logger.info(f"[CHAT] Generating response for user {user_id}...")
        result = chat_manager.generate_chat_response(
            user_message=user_message,
            user_id=user_id,
            level=level,
            topic=topic
        )
        logger.info(f"[CHAT] Response generated, success: {result.get('success')}")
        
        if not result.get('success'):
            await message.answer(
                "Извините, произошла ошибка. Попробуйте еще раз.",
                reply_markup=get_chat_controls()
            )
            return
        
        response = result.get('response', '')
        errors = result.get('errors', {})
        
        # Escape markdown in response to avoid parsing errors
        response_escaped = escape_markdown(response) if response else ""
        user_message_escaped = escape_markdown(user_message) if user_message else ""
        corrected_escaped = escape_markdown(errors.get('corrected', user_message)) if errors.get('corrected') else user_message_escaped
        explanation_escaped = escape_markdown(errors.get('explanation', '')) if errors.get('explanation') else ""
        
        # Format response
        response_text = f"🤖 *ИИ:*\n{response_escaped}\n"
        
        # Add error correction if any
        if errors.get('has_errors'):
            response_text += f"\n━━━━━━━━━━━━━━━━━━━━\n"
            response_text += f"✏️ *Исправление:*\n"
            response_text += f"Было: {corrected_escaped}\n"
            if explanation_escaped:
                response_text += f"💡 {explanation_escaped}\n"
        
        # Save message
        chat_manager.save_message(
            user_id=user_id,
            message=user_message,
            response=response,
            level=level,
            topic=topic,
            errors=errors
        )
        
        # Send text response
        logger.info(f"[CHAT] Sending response to user {user_id}")
        try:
            sent_message = await message.answer(
                response_text,
                parse_mode="Markdown",
                reply_markup=get_chat_controls()
            )
            logger.info(f"[CHAT] Response sent successfully to user {user_id}, message_id: {sent_message.message_id}")
        except Exception as send_error:
            logger.error(f"[CHAT] Error sending response to user {user_id}: {send_error}", exc_info=True)
            # Try without Markdown if Markdown fails
            try:
                sent_message = await message.answer(
                    response_text.replace('*', '').replace('_', '').replace('`', ''),
                    reply_markup=get_chat_controls()
                )
                logger.info(f"[CHAT] Response sent without Markdown to user {user_id}, message_id: {sent_message.message_id}")
            except Exception as send_error2:
                logger.error(f"[CHAT] Error sending response without Markdown: {send_error2}", exc_info=True)
                await message.answer(
                    "Извините, произошла ошибка при отправке ответа. Попробуйте еще раз.",
                    reply_markup=get_chat_controls()
                )
        
        # Optionally send audio response
        # Generate audio from AI response
        try:
            audio_bytes = generate_audio_bytes(response, lang='en', slow=False)
            if audio_bytes:
                audio_bytes.seek(0)
                audio_data = audio_bytes.read()
                if audio_data and len(audio_data) > 0:
                    await message.answer_audio(
                        audio=BufferedInputFile(
                            file=audio_data,
                            filename="ai_response.mp3"
                        ),
                        caption="🔊 Аудио ответ ИИ",
                        title="AI Response"
                    )
        except Exception as audio_error:
            logger.debug(f"Could not generate audio response: {audio_error}")
            # Audio is optional, so we don't show error to user
        
    except Exception as e:
        logger.error(f"Error in chat message handler: {e}")
        await message.answer(
            "Произошла ошибка при обработке сообщения. Попробуйте еще раз.",
            reply_markup=get_chat_controls()
        )

@dp.callback_query(F.data == "chat_settings")
async def chat_settings_callback(callback: types.CallbackQuery):
    """Chat settings"""
    user_id = callback.from_user.id
    user = db.get_user(user_id)
    level = user.get('current_level', 'A1')
    
    text = f"⚙️ *Настройки чата*\n\n"
    text += f"Текущий уровень: *{level}*\n"
    text += "Чат автоматически адаптируется под ваш уровень.\n\n"
    text += "Чтобы изменить уровень, пройдите тест уровня в главном меню."
    
    await callback.message.edit_text(
        text,
        parse_mode="Markdown",
        reply_markup=get_back_to_menu_button()
    )
    await callback.answer()

@dp.callback_query(F.data == "chat_history")
async def chat_history_callback(callback: types.CallbackQuery):
    """Show chat history"""
    user_id = callback.from_user.id
    history = db.get_chat_history(user_id, limit=5)
    
    if not history:
        text = "📜 История чатов пуста.\n\nНачните чат, чтобы увидеть историю здесь."
    else:
        text = "📜 *Последние сообщения:*\n\n"
        for i, msg in enumerate(history[-5:], 1):
            text += f"*{i}.* {msg.get('message', '')[:50]}...\n"
            text += f"   → {msg.get('response', '')[:50]}...\n\n"
    
    await callback.message.edit_text(
        text,
        parse_mode="Markdown",
        reply_markup=get_back_to_menu_button()
    )
    await callback.answer()

# ========== Notification Settings ==========
@dp.callback_query(F.data == "notification_settings")
async def notification_settings_callback(callback: types.CallbackQuery):
    """Notification settings menu"""
    user_id = callback.from_user.id
    
    settings = db.get_notification_settings(user_id)
    
    settings_text = f"""
🔔 *Настройки уведомлений*

⏰ Время напоминаний: *{settings.get('reminder_time', '09:00')}*

*Включенные уведомления:*
{'✅' if settings.get('daily_words_enabled') else '❌'} Новые слова
{'✅' if settings.get('review_reminder_enabled') else '❌'} Повторение слов
{'✅' if settings.get('word_of_day_enabled') else '❌'} Слово дня
{'✅' if settings.get('achievement_notifications') else '❌'} Достижения

Выберите действие:
"""
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="⏰ Изменить время", callback_data="set_reminder_time"),
            InlineKeyboardButton(text="📚 Новые слова", callback_data=f"toggle_notif_daily_words")
        ],
        [
            InlineKeyboardButton(text="🔄 Повторение", callback_data=f"toggle_notif_review"),
            InlineKeyboardButton(text="📖 Слово дня", callback_data=f"toggle_notif_word_of_day")
        ],
        [
            InlineKeyboardButton(text="🏆 Достижения", callback_data=f"toggle_notif_achievements")
        ],
        [
            InlineKeyboardButton(text="🔙 Настройки", callback_data="settings")
        ]
    ])
    
    await callback.message.edit_text(settings_text, parse_mode="Markdown", reply_markup=keyboard)
    await callback.answer()

@dp.callback_query(F.data.startswith("toggle_notif_"))
async def toggle_notification_callback(callback: types.CallbackQuery):
    """Toggle notification setting"""
    user_id = callback.from_user.id
    setting_type = callback.data.replace("toggle_notif_", "")
    
    settings = db.get_notification_settings(user_id)
    
    # Toggle the setting
    if setting_type == "daily_words":
        settings['daily_words_enabled'] = not settings.get('daily_words_enabled', True)
    elif setting_type == "review":
        settings['review_reminder_enabled'] = not settings.get('review_reminder_enabled', True)
    elif setting_type == "word_of_day":
        settings['word_of_day_enabled'] = not settings.get('word_of_day_enabled', True)
    elif setting_type == "achievements":
        settings['achievement_notifications'] = not settings.get('achievement_notifications', True)
    
    db.update_notification_settings(user_id, settings)
    
    await callback.answer(f"Настройка {'включена' if settings.get(setting_type.replace('_', '_'), True) else 'выключена'}")
    # Refresh settings menu
    await notification_settings_callback(callback)

# ========== Goals System ==========
@dp.callback_query(F.data == "goals_menu")
async def goals_menu_callback(callback: types.CallbackQuery):
    """Goals menu"""
    user_id = callback.from_user.id
    
    if not db.has_completed_level_test(user_id):
        await callback.message.edit_text(
            BotMessages.ERROR_NO_LEVEL_TEST,
            parse_mode="Markdown",
            reply_markup=get_welcome_menu()
        )
        await callback.answer()
        return
    
    goals = db.get_user_goals(user_id, include_completed=False)
    
    goals_text = "🎯 *Мои цели*\n\n"
    
    if not goals:
        goals_text += "У вас пока нет активных целей.\n\n"
        goals_text += "Создайте цель, чтобы мотивировать себя!"
    else:
        for goal in goals:
            goal_type = goal.get('goal_type', 'unknown')
            target = goal.get('target_value', 0)
            current = goal.get('current_value', 0)
            progress = (current / target * 100) if target > 0 else 0
            
            goal_type_names = {
                'daily_words': 'Слов в день',
                'weekly_words': 'Слов в неделю',
                'monthly_words': 'Слов в месяц',
                'total_words': 'Всего слов',
                'streak_days': 'Дней подряд'
            }
            
            goal_name = goal_type_names.get(goal_type, goal_type)
            progress_bar = create_progress_bar(current, target)
            
            goals_text += f"📌 *{goal_name}*\n"
            goals_text += f"{progress_bar}\n"
            goals_text += f"{current}/{target} ({progress:.0f}%)\n\n"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="➕ Создать цель", callback_data="create_goal")
        ],
        [
            InlineKeyboardButton(text="📊 Завершенные", callback_data="completed_goals")
        ],
        [
            InlineKeyboardButton(text="🔙 Настройки", callback_data="settings")
        ]
    ])
    
    await callback.message.edit_text(goals_text, parse_mode="Markdown", reply_markup=keyboard)
    await callback.answer()

@dp.callback_query(F.data == "create_goal")
async def create_goal_callback(callback: types.CallbackQuery, state: FSMContext):
    """Start creating a goal"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📅 Слов в день", callback_data="goal_type_daily_words"),
            InlineKeyboardButton(text="📆 Слов в неделю", callback_data="goal_type_weekly_words")
        ],
        [
            InlineKeyboardButton(text="📊 Слов в месяц", callback_data="goal_type_monthly_words"),
            InlineKeyboardButton(text="🎯 Всего слов", callback_data="goal_type_total_words")
        ],
        [
            InlineKeyboardButton(text="🔥 Дней подряд", callback_data="goal_type_streak_days")
        ],
        [
            InlineKeyboardButton(text="🔙 Цели", callback_data="goals_menu")
        ]
    ])
    
    await callback.message.edit_text(
        "🎯 *Создание цели*\n\nВыберите тип цели:",
        parse_mode="Markdown",
        reply_markup=keyboard
    )
    await callback.answer()

@dp.callback_query(F.data.startswith("goal_type_"))
async def goal_type_selected_callback(callback: types.CallbackQuery, state: FSMContext):
    """Goal type selected, now ask for target value"""
    goal_type = callback.data.replace("goal_type_", "")
    
    await state.update_data(goal_type=goal_type)
    await state.set_state(GoalStates.setting_target)
    
    goal_type_names = {
        'daily_words': 'слов в день',
        'weekly_words': 'слов в неделю',
        'monthly_words': 'слов в месяц',
        'total_words': 'всего слов',
        'streak_days': 'дней подряд'
    }
    
    goal_name = goal_type_names.get(goal_type, goal_type)
    
    await callback.message.edit_text(
        f"🎯 *Создание цели*\n\nТип: {goal_name}\n\nВведите целевое значение (число):",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="❌ Отмена", callback_data="goals_menu")]
        ])
    )
    await callback.answer()

@dp.message(GoalStates.setting_target)
async def goal_target_set(message: types.Message, state: FSMContext):
    """Set goal target value"""
    try:
        target_value = int(message.text)
        if target_value <= 0:
            raise ValueError
        
        data = await state.get_data()
        goal_type = data.get('goal_type')
        
        # Create goal
        goal_id = db.create_goal(message.from_user.id, goal_type, target_value)
        
        await message.answer(
            f"✅ *Цель создана!*\n\nМы будем отслеживать ваш прогресс к этой цели.",
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_button()
        )
        
        await state.clear()
        
    except ValueError:
        await message.answer("❌ Пожалуйста, введите положительное число.")

# ========== Friends System ==========
@dp.callback_query(F.data == "friends_menu")
async def friends_menu_callback(callback: types.CallbackQuery):
    """Friends menu"""
    user_id = callback.from_user.id
    
    if not db.has_completed_level_test(user_id):
        await callback.message.edit_text(
            BotMessages.ERROR_NO_LEVEL_TEST,
            parse_mode="Markdown",
            reply_markup=get_welcome_menu()
        )
        await callback.answer()
        return
    
    friends = db.get_user_friends(user_id)
    requests = db.get_friend_requests(user_id)
    
    friends_text = "👥 *Друзья*\n\n"
    
    if requests:
        friends_text += f"📩 *Запросы в друзья:* {len(requests)}\n\n"
    
    if friends:
        friends_text += f"✅ *Друзья:* {len(friends)}\n\n"
        for friend in friends[:5]:  # Show first 5
            username = friend.get('username') or friend.get('first_name', 'Пользователь')
            level = friend.get('user_level', 1)
            xp = friend.get('total_xp', 0)
            friends_text += f"• {username} - Уровень {level} ({xp} XP)\n"
    else:
        friends_text += "У вас пока нет друзей.\n\nДобавьте друзей, чтобы соревноваться!"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="➕ Добавить друга", callback_data="add_friend"),
            InlineKeyboardButton(text="📩 Запросы", callback_data="friend_requests")
        ],
        [
            InlineKeyboardButton(text="🔙 Настройки", callback_data="settings")
        ]
    ])
    
    await callback.message.edit_text(friends_text, parse_mode="Markdown", reply_markup=keyboard)
    await callback.answer()

@dp.callback_query(F.data == "add_friend")
async def add_friend_callback(callback: types.CallbackQuery, state: FSMContext):
    """Start adding a friend"""
    await state.set_state(FriendStates.entering_username)
    
    await callback.message.edit_text(
        "👥 *Добавление друга*\n\nВведите username друга (без @):",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="❌ Отмена", callback_data="friends_menu")]
        ])
    )
    await callback.answer()

@dp.message(FriendStates.entering_username)
async def friend_username_entered(message: types.Message, state: FSMContext):
    """Process friend username"""
    username = message.text.strip().replace('@', '')
    user_id = message.from_user.id
    
    result = db.add_friend_request(user_id, username)
    
    if result is None:
        await message.answer("❌ Пользователь не найден. Проверьте username и попробуйте снова.")
    elif isinstance(result, dict) and result.get('status'):
        status = result['status']
        if status == 'pending':
            await message.answer("⏳ Запрос в друзья уже отправлен.")
        elif status == 'accepted':
            await message.answer("✅ Этот пользователь уже ваш друг!")
    else:
        friend_name = result.get('first_name', username)
        await message.answer(
            f"✅ Запрос в друзья отправлен пользователю {friend_name}!\n\nОжидайте подтверждения.",
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_button()
        )
    
    await state.clear()

@dp.callback_query(F.data == "friend_requests")
async def friend_requests_callback(callback: types.CallbackQuery):
    """Show friend requests"""
    user_id = callback.from_user.id
    requests = db.get_friend_requests(user_id)
    
    if not requests:
        await callback.message.edit_text(
            "📩 *Запросы в друзья*\n\nУ вас нет новых запросов.",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔙 Друзья", callback_data="friends_menu")]
            ])
        )
        await callback.answer()
        return
    
    requests_text = "📩 *Запросы в друзья*\n\n"
    
    keyboard_buttons = []
    for req in requests:
        username = req.get('username') or req.get('first_name', 'Пользователь')
        friend_id = req.get('user_id')
        requests_text += f"• {username}\n"
        keyboard_buttons.append([
            InlineKeyboardButton(text=f"✅ Принять", callback_data=f"accept_friend_{friend_id}"),
            InlineKeyboardButton(text=f"❌ Отклонить", callback_data=f"reject_friend_{friend_id}")
        ])
    
    keyboard_buttons.append([InlineKeyboardButton(text="🔙 Друзья", callback_data="friends_menu")])
    keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)
    
    await callback.message.edit_text(requests_text, parse_mode="Markdown", reply_markup=keyboard)
    await callback.answer()

@dp.callback_query(F.data.startswith("accept_friend_"))
async def accept_friend_callback(callback: types.CallbackQuery):
    """Accept friend request"""
    friend_id = int(callback.data.replace("accept_friend_", ""))
    user_id = callback.from_user.id
    
    db.accept_friend_request(user_id, friend_id)
    
    await callback.answer("✅ Запрос принят!")
    await friend_requests_callback(callback)

@dp.callback_query(F.data == "set_category")
async def set_category_callback(callback: types.CallbackQuery):
    """Category selection"""
    await callback.message.edit_text(
        "📂 *Выбор категории*\n\nВыберите интересующую вас категорию:",
        parse_mode="Markdown",
        reply_markup=get_category_menu()
    )
    await callback.answer()

@dp.callback_query(F.data.startswith("cat_"))
async def category_selected_callback(callback: types.CallbackQuery):
    """Handle category selection"""
    user_id = callback.from_user.id
    category = callback.data.split("_")[1]
    
    db.update_user_category(user_id, category)
    
    await callback.message.edit_text(
        f"✅ Категория изменена на: *{category.capitalize()}*\n\nТеперь вы будете изучать слова из этой категории.",
        parse_mode="Markdown",
        reply_markup=get_back_to_menu_button()
    )
    await callback.answer(f"Категория: {category.capitalize()}")

@dp.callback_query(F.data == "set_level")
async def set_level_callback(callback: types.CallbackQuery):
    """Level selection"""
    await callback.message.edit_text(
        "📊 *Выбор уровня*\n\nВыберите ваш текущий уровень английского (CEFR):",
        parse_mode="Markdown",
        reply_markup=get_level_menu()
    )
    await callback.answer()

# IMPORTANT: level_test handler must be registered BEFORE level_selected_callback
# to avoid being intercepted by the startswith("level_") filter
@dp.callback_query(F.data == "level_test")
async def level_test_callback(callback: types.CallbackQuery, state: FSMContext):
    """Start CEFR level test"""
    user_id = callback.from_user.id
    logger.info(f"User {user_id} starting level test")
    
    # Always answer callback first to remove loading
    try:
        await callback.answer()
    except:
        pass
    
    try:
        # Get questions from all levels (optimized - load all at once)
        all_questions = []
        levels = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']
        
        # Load all questions in one go (cache is already built)
        questions_by_level = _get_questions_by_level()
        for level in levels:
            level_questions = questions_by_level.get(level, [])[:5]  # Get up to 5 questions per level
            all_questions.extend(level_questions)
        
        logger.info(f"Total questions loaded: {len(all_questions)}")
        
        if not all_questions:
            logger.error("No questions found for level test!")
            try:
                await callback.message.edit_text(
                    "❌ Ошибка: вопросы теста не найдены.\n\nПожалуйста, попробуйте позже или обратитесь к администратору.",
                    parse_mode="Markdown",
                    reply_markup=get_back_to_menu_button()
                )
            except:
                await callback.message.answer(
                    "❌ Ошибка: вопросы теста не найдены.\n\nПожалуйста, попробуйте позже.",
                    parse_mode="Markdown",
                    reply_markup=get_back_to_menu_button()
                )
            return
        
        # Initialize test state
        await state.set_state(LevelTestStates.testing)
        await state.update_data(
            questions=all_questions,
            current_question=0,
            scores_by_level={level: [0, 0] for level in levels},
            answers=[]
        )
        
        # Show first question
        question = all_questions[0]
        question_num = 1
        total_questions = len(all_questions)
        
        logger.info(f"Showing question 1/{total_questions}: {question['question'][:50]}...")
        
        # Escape Markdown special characters in question text
        question_text = escape_markdown(question['question'])
        
        try:
            await callback.message.edit_text(
                f"📈 *Тест уровня CEFR*\n\nВопрос {question_num}/{total_questions}\n\n{question_text}",
                parse_mode="Markdown",
                reply_markup=get_answer_options(question['options'], question['correct'], f"level_{0}")
            )
        except Exception as e:
            logger.error(f"Error editing message: {e}", exc_info=True)
            # Try without Markdown if it fails
            try:
                await callback.message.edit_text(
                    f"📈 Тест уровня CEFR\n\nВопрос {question_num}/{total_questions}\n\n{question['question']}",
                    reply_markup=get_answer_options(question['options'], question['correct'], f"level_{0}")
                )
            except Exception as e2:
                logger.error(f"Error sending message without Markdown: {e2}")
                # Try to send new message instead
                await callback.message.answer(
                    f"📈 Тест уровня CEFR\n\nВопрос {question_num}/{total_questions}\n\n{question['question']}",
                    reply_markup=get_answer_options(question['options'], question['correct'], f"level_{0}")
                )
            
    except Exception as e:
        logger.error(f"Error in level_test_callback: {e}", exc_info=True)
        try:
            await callback.message.edit_text(
                f"❌ Произошла ошибка при загрузке теста.\n\nПожалуйста, попробуйте позже.",
                parse_mode="Markdown",
                reply_markup=get_back_to_menu_button()
            )
        except:
            await callback.message.answer(
                f"❌ Произошла ошибка при загрузке теста.\n\nПожалуйста, попробуйте позже.",
                parse_mode="Markdown",
                reply_markup=get_back_to_menu_button()
            )

@dp.callback_query(F.data.startswith("level_"))
async def level_selected_callback(callback: types.CallbackQuery):
    """Handle level selection"""
    # Skip if it's level_test - it has its own handler that should be registered first
    if callback.data == "level_test":
        return  # Let level_test_callback handle it
    
    user_id = callback.from_user.id
    data_parts = callback.data.split("_")
    
    # Check if it's a valid level selection (level_A1, level_A2, etc.)
    if len(data_parts) != 2:
        await callback.answer("Ошибка: неверный формат уровня", show_alert=True)
        logger.error(f"Invalid callback_data format: {callback.data}")
        return
    
    level = data_parts[1]
    
    # Validate level - must be one of the CEFR levels
    valid_levels = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']
    if level not in valid_levels:
        await callback.answer(f"Ошибка: неверный уровень '{level}'", show_alert=True)
        logger.error(f"Invalid level selected: {level} from callback_data: {callback.data}")
        return
    
    level_name = CEFR_LEVELS.get(level, 'Unknown')
    logger.info(f"User {user_id} changing level to {level} ({level_name})")
    
    db.update_user_level(user_id, level, test_completed=False)  # Manual level change doesn't mark test as completed
    
    await callback.message.edit_text(
        f"✅ Уровень изменен на: *{level} ({level_name})*\n\nТеперь вы будете изучать слова этого уровня.",
        parse_mode="Markdown",
        reply_markup=get_back_to_menu_button()
    )
    await callback.answer(f"Уровень: {level}")

@dp.callback_query(F.data == "about_bot")
async def about_bot_callback(callback: types.CallbackQuery):
    """About bot information"""
    about_text = """
ℹ️ *О боте NursEnglishBot 2.0*

Самый функциональный бот для изучения английского языка!

*Основные возможности:*
• 🧠 Система интервального повторения (SRS)
• 📊 Определение уровня CEFR (A1-C2)
• 📚 Расширенные карточки слов
• 🎯 Персонализированное обучение
• 📝 Различные режимы тренировки
• 📊 Детальная статистика прогресса

*Перед началом обучения необходимо пройти тест уровня, чтобы мы могли подобрать для вас подходящие слова и упражнения!*
"""
    await callback.message.edit_text(
        about_text,
        parse_mode="Markdown",
        reply_markup=get_welcome_menu()
    )
    await callback.answer()

# ========== Phrases and Idioms ==========
@dp.callback_query(F.data == "phrases")
async def phrases_callback(callback: types.CallbackQuery):
    """Show phrases"""
    user_id = callback.from_user.id
    
    if not db.has_completed_level_test(user_id):
        await callback.message.edit_text(
            BotMessages.ERROR_NO_LEVEL_TEST,
            parse_mode="Markdown",
            reply_markup=get_welcome_menu()
        )
        await callback.answer()
        return
    
    user = db.get_user(user_id)
    user_level = user.get('current_level', 'A1') if user else 'A1'
    
    phrases = db.get_phrases(level=user_level, limit=5)
    
    if not phrases:
        await callback.message.edit_text(
            "📝 *Фразы*\n\nФразы для вашего уровня пока не добавлены. Скоро они появятся!",
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_button()
        )
        await callback.answer()
        return
    
    phrases_text = "📝 *Полезные фразы*\n\n"
    
    for phrase in phrases:
        phrases_text += f"💬 *{phrase.get('phrase', '')}*\n"
        phrases_text += f"🇷🇺 {phrase.get('translation', '')}\n"
        if phrase.get('explanation'):
            phrases_text += f"💡 {phrase.get('explanation')}\n"
        phrases_text += "\n"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📚 Изучить еще", callback_data="phrases")
        ],
        [
            InlineKeyboardButton(text="🔙 Главное меню", callback_data="main_menu")
        ]
    ])
    
    await callback.message.edit_text(phrases_text, parse_mode="Markdown", reply_markup=keyboard)
    await callback.answer()

@dp.callback_query(F.data == "idioms")
async def idioms_callback(callback: types.CallbackQuery):
    """Show idioms"""
    user_id = callback.from_user.id
    
    if not db.has_completed_level_test(user_id):
        await callback.message.edit_text(
            BotMessages.ERROR_NO_LEVEL_TEST,
            parse_mode="Markdown",
            reply_markup=get_welcome_menu()
        )
        await callback.answer()
        return
    
    user = db.get_user(user_id)
    user_level = user.get('current_level', 'A1') if user else 'A1'
    
    idioms = db.get_idioms(level=user_level, limit=5)
    
    if not idioms:
        await callback.message.edit_text(
            "🎭 *Идиомы*\n\nИдиомы для вашего уровня пока не добавлены. Скоро они появятся!",
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_button()
        )
        await callback.answer()
        return
    
    idioms_text = "🎭 *Английские идиомы*\n\n"
    
    for idiom in idioms:
        idioms_text += f"💬 *{idiom.get('idiom', '')}*\n"
        idioms_text += f"🇷🇺 {idiom.get('translation', '')}\n"
        if idiom.get('meaning'):
            idioms_text += f"💡 {idiom.get('meaning')}\n"
        idioms_text += "\n"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📚 Изучить еще", callback_data="idioms")
        ],
        [
            InlineKeyboardButton(text="🔙 Главное меню", callback_data="main_menu")
        ]
    ])
    
    await callback.message.edit_text(idioms_text, parse_mode="Markdown", reply_markup=keyboard)
    await callback.answer()

@dp.callback_query(F.data == "quiz")
async def quiz_callback(callback: types.CallbackQuery):
    """Start quiz - show training modes"""
    await callback.message.edit_text(
        "📝 *Режимы Тренировки*\n\nВыберите тип тренировки:",
        parse_mode="Markdown",
        reply_markup=get_training_modes_menu()
    )
    await callback.answer()

# ========== Recommendations System ==========
@dp.callback_query(F.data == "recommendations")
async def recommendations_callback(callback: types.CallbackQuery):
    """Show personalized recommendations"""
    user_id = callback.from_user.id
    
    if not db.has_completed_level_test(user_id):
        await callback.message.edit_text(
            BotMessages.ERROR_NO_LEVEL_TEST,
            parse_mode="Markdown",
            reply_markup=get_welcome_menu()
        )
        await callback.answer()
        return
    
    recommendations = db.get_recommendations(user_id, limit=5)
    
    rec_text = "💡 *Персональные рекомендации*\n\n"
    
    # Recommended words
    if recommendations.get('words'):
        rec_text += "📚 *Рекомендуемые слова:*\n"
        for word in recommendations['words'][:5]:
            rec_text += f"• {word['word']} - {word.get('translations', {}).get('ru', '')}\n"
        rec_text += "\n"
    
    # Recommended categories
    if recommendations.get('categories'):
        rec_text += "📂 *Рекомендуемые категории:*\n"
        for cat in recommendations['categories']:
            rec_text += f"• {cat.capitalize()}\n"
        rec_text += "\n"
    
    # Weak areas
    if recommendations.get('weak_areas'):
        rec_text += "⚠️ *Слабые места (требуют повторения):*\n"
        for item in recommendations['weak_areas'][:5]:
            word = item['word']
            accuracy = item['accuracy']
            rec_text += f"• {word['word']} - точность {accuracy:.0f}%\n"
        rec_text += "\n"
    
    if not recommendations.get('words') and not recommendations.get('categories') and not recommendations.get('weak_areas'):
        rec_text += "Продолжайте учиться, чтобы получить персональные рекомендации!"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📚 Изучить рекомендованные", callback_data="study_words")
        ],
        [
            InlineKeyboardButton(text="🔄 Повторить слабые места", callback_data="review_weak_words")
        ],
        [
            InlineKeyboardButton(text="🔙 Главное меню", callback_data="main_menu")
        ]
    ])
    
    await callback.message.edit_text(rec_text, parse_mode="Markdown", reply_markup=keyboard)
    await callback.answer()

@dp.callback_query(F.data == "review_weak_words")
async def review_weak_words_callback(callback: types.CallbackQuery, state: FSMContext):
    """Review weak words"""
    user_id = callback.from_user.id
    
    weak_words = db.get_weak_words(user_id, limit=1)
    
    if not weak_words:
        await callback.message.edit_text(
            "✅ У вас нет слабых мест! Все слова изучены хорошо.",
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_button()
        )
        await callback.answer()
        return
    
    item = weak_words[0]
    word = item['word']
    
    word_card = format_review_word_card(word)
    word_card += f"\n\n⚠️ *Точность:* {item['accuracy']:.0f}%"
    word_card += "\n━━━━━━━━━━━━━━━━━━━━\n"
    word_card += BotMessages.SRS_INSTRUCTION
    
    await state.set_state(StudyStates.reviewing_word)
    await state.update_data(word_id=word["id"], word=word, is_new_word=False)
    
    await callback.message.edit_text(
        word_card,
        parse_mode="Markdown",
        reply_markup=get_srs_quality_buttons(word_id=word["id"])
    )
    await callback.answer()

# ========== Analytics System ==========
@dp.callback_query(F.data == "analytics")
async def analytics_callback(callback: types.CallbackQuery):
    """Show detailed analytics"""
    user_id = callback.from_user.id
    
    if not db.has_completed_level_test(user_id):
        await callback.message.edit_text(
            BotMessages.ERROR_NO_LEVEL_TEST,
            parse_mode="Markdown",
            reply_markup=get_welcome_menu()
        )
        await callback.answer()
        return
    
    # Get analytics data
    history = db.get_study_history(user_id, days=30)
    weak_words = db.get_weak_words(user_id, limit=5)
    strong_words = db.get_strength_words(user_id, limit=5)
    stats = db.get_user_statistics(user_id)
    
    analytics_text = "📈 *Детальная аналитика*\n\n"
    
    # Study history summary
    if history:
        total_studied = sum(d.get('words_studied', 0) for d in history)
        total_reviewed = sum(d.get('words_reviewed', 0) for d in history)
        total_correct = sum(d.get('correct_answers', 0) for d in history)
        total_answers = sum(d.get('total_answers', 0) for d in history)
        avg_accuracy = (total_correct / total_answers * 100) if total_answers > 0 else 0
        
        analytics_text += f"📊 *За последние 30 дней:*\n"
        analytics_text += f"• Изучено слов: {total_studied}\n"
        analytics_text += f"• Повторено слов: {total_reviewed}\n"
        analytics_text += f"• Средняя точность: {avg_accuracy:.1f}%\n\n"
    
    # Weak words
    if weak_words:
        analytics_text += "⚠️ *Слабые места:*\n"
        for item in weak_words[:5]:
            word = item['word']
            accuracy = item['accuracy']
            analytics_text += f"• {word['word']} - {accuracy:.0f}% ({item['times_correct']}/{item['times_reviewed']})\n"
        analytics_text += "\n"
    
    # Strong words
    if strong_words:
        analytics_text += "✅ *Сильные стороны:*\n"
        for item in strong_words[:5]:
            word = item['word']
            accuracy = item['accuracy']
            analytics_text += f"• {word['word']} - {accuracy:.0f}%\n"
        analytics_text += "\n"
    
    # Overall stats
    analytics_text += f"📊 *Общая статистика:*\n"
    analytics_text += f"• Изучено слов: {stats.get('total_words_learned', 0)}\n"
    analytics_text += f"• Точность: {stats.get('accuracy', 0):.1f}%\n"
    analytics_text += f"• Серия дней: {stats.get('streak_days', 0)}\n"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📊 История изучения", callback_data="study_history")
        ],
        [
            InlineKeyboardButton(text="⚠️ Слабые места", callback_data="weak_words_list")
        ],
        [
            InlineKeyboardButton(text="✅ Сильные стороны", callback_data="strong_words_list")
        ],
        [
            InlineKeyboardButton(text="🔙 Главное меню", callback_data="main_menu")
        ]
    ])
    
    await callback.message.edit_text(analytics_text, parse_mode="Markdown", reply_markup=keyboard)
    await callback.answer()

@dp.callback_query(F.data == "study_history")
async def study_history_callback(callback: types.CallbackQuery):
    """Show study history"""
    user_id = callback.from_user.id
    
    history = db.get_study_history(user_id, days=7)  # Last 7 days
    
    if not history:
        await callback.message.edit_text(
            "📊 *История изучения*\n\nЗа последние 7 дней активности не было.",
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_button()
        )
        await callback.answer()
        return
    
    history_text = "📊 *История изучения (7 дней)*\n\n"
    
    for day_data in history[:7]:
        date = day_data.get('date', '')
        studied = day_data.get('words_studied', 0)
        reviewed = day_data.get('words_reviewed', 0)
        new_words = day_data.get('new_words_studied', 0)
        
        try:
            date_obj = datetime.fromisoformat(date)
            date_str = date_obj.strftime('%d.%m')
        except:
            date_str = date[:5] if len(date) >= 5 else date
        
        history_text += f"📅 *{date_str}*\n"
        history_text += f"  Новых: {new_words} | Повторено: {reviewed}\n\n"
    
    await callback.message.edit_text(
        history_text,
        parse_mode="Markdown",
        reply_markup=get_back_to_menu_button()
    )
    await callback.answer()

@dp.callback_query(F.data == "weak_words_list")
async def weak_words_list_callback(callback: types.CallbackQuery):
    """Show list of weak words"""
    user_id = callback.from_user.id
    
    weak_words = db.get_weak_words(user_id, limit=10)
    
    if not weak_words:
        await callback.message.edit_text(
            "✅ *Слабые места*\n\nУ вас нет слов с низкой точностью! Отлично!",
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_button()
        )
        await callback.answer()
        return
    
    weak_text = "⚠️ *Слабые места (требуют повторения)*\n\n"
    
    for i, item in enumerate(weak_words, 1):
        word = item['word']
        accuracy = item['accuracy']
        weak_text += f"{i}. *{word['word']}*\n"
        weak_text += f"   Точность: {accuracy:.0f}% ({item['times_correct']}/{item['times_reviewed']})\n\n"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🔄 Повторить эти слова", callback_data="review_weak_words")
        ],
        [
            InlineKeyboardButton(text="🔙 Аналитика", callback_data="analytics")
        ]
    ])
    
    await callback.message.edit_text(weak_text, parse_mode="Markdown", reply_markup=keyboard)
    await callback.answer()

@dp.callback_query(F.data == "strong_words_list")
async def strong_words_list_callback(callback: types.CallbackQuery):
    """Show list of strong words"""
    user_id = callback.from_user.id
    
    strong_words = db.get_strength_words(user_id, limit=10)
    
    if not strong_words:
        await callback.message.edit_text(
            "✅ *Сильные стороны*\n\nПродолжайте учиться, чтобы увидеть свои сильные стороны!",
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_button()
        )
        await callback.answer()
        return
    
    strong_text = "✅ *Сильные стороны*\n\n"
    
    for i, item in enumerate(strong_words, 1):
        word = item['word']
        accuracy = item['accuracy']
        strong_text += f"{i}. *{word['word']}*\n"
        strong_text += f"   Точность: {accuracy:.0f}% ({item['times_reviewed']} повторений)\n\n"
    
    await callback.message.edit_text(
        strong_text,
        parse_mode="Markdown",
        reply_markup=get_back_to_menu_button()
    )
    await callback.answer()

@dp.callback_query(F.data == "training_modes")
async def training_modes_callback(callback: types.CallbackQuery):
    """Show training modes menu"""
    await quiz_callback(callback)

# ========== New Exercise Types ==========
@dp.callback_query(F.data == "training_phrases")
async def training_phrases_callback(callback: types.CallbackQuery, state: FSMContext):
    """Phrase completion training"""
    user_id = callback.from_user.id
    
    if not db.has_completed_level_test(user_id):
        await callback.message.edit_text(
            BotMessages.ERROR_NO_LEVEL_TEST,
            parse_mode="Markdown",
            reply_markup=get_welcome_menu()
        )
        await callback.answer()
        return
    
    user = db.get_user(user_id)
    user_level = user.get('current_level', 'A1') if user else 'A1'
    
    phrases = db.get_phrases(level=user_level, limit=10)
    
    if not phrases:
        await callback.message.edit_text(
            "💬 *Тренировка фраз*\n\nФразы для вашего уровня пока не добавлены.",
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_button()
        )
        await callback.answer()
        return
    
    phrase = random.choice(phrases)
    
    # Create exercise: show translation, ask for phrase
    exercise_text = f"💬 *Тренировка фраз*\n\n"
    exercise_text += f"🇷🇺 *Перевод:* {phrase.get('translation', '')}\n\n"
    exercise_text += f"Напишите английскую фразу:"
    
    await state.set_state(TrainingStates.translation)
    await state.update_data(
        phrase_id=phrase.get('id'),
        correct_answer=phrase.get('phrase', ''),
        exercise_type='phrase'
    )
    
    await callback.message.edit_text(
        exercise_text,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="❌ Пропустить", callback_data="skip_exercise")]
        ])
    )
    await callback.answer()

@dp.callback_query(F.data == "training_idioms")
async def training_idioms_callback(callback: types.CallbackQuery, state: FSMContext):
    """Idiom meaning training"""
    user_id = callback.from_user.id
    
    if not db.has_completed_level_test(user_id):
        await callback.message.edit_text(
            BotMessages.ERROR_NO_LEVEL_TEST,
            parse_mode="Markdown",
            reply_markup=get_welcome_menu()
        )
        await callback.answer()
        return
    
    user = db.get_user(user_id)
    user_level = user.get('current_level', 'A1') if user else 'A1'
    
    idioms = db.get_idioms(level=user_level, limit=10)
    
    if not idioms:
        await callback.message.edit_text(
            "🎭 *Тренировка идиом*\n\nИдиомы для вашего уровня пока не добавлены.",
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_button()
        )
        await callback.answer()
        return
    
    idiom = random.choice(idioms)
    
    # Create exercise: show idiom, ask for meaning
    exercise_text = f"🎭 *Тренировка идиом*\n\n"
    exercise_text += f"💬 *Идиома:* {idiom.get('idiom', '')}\n\n"
    exercise_text += f"Что означает эта идиома?"
    
    # Generate options
    correct_meaning = idiom.get('meaning', '')
    other_idioms = [i for i in idioms if i.get('id') != idiom.get('id')]
    wrong_meanings = [i.get('meaning', '') for i in other_idioms[:3] if i.get('meaning')]
    
    # Ensure we have at least 2 options
    while len(wrong_meanings) < 3:
        wrong_meanings.append("Не знаю")
    
    options = [correct_meaning] + wrong_meanings[:3]
    random.shuffle(options)
    correct_index = options.index(correct_meaning)
    
    await state.set_state(TrainingStates.translation)
    await state.update_data(
        idiom_id=idiom.get('id'),
        correct_index=correct_index,
        exercise_type='idiom'
    )
    
    keyboard = get_answer_options(options, correct_index, f"idiom_{idiom.get('id')}")
    
    await callback.message.edit_text(
        exercise_text,
        parse_mode="Markdown",
        reply_markup=keyboard
    )
    await callback.answer()

@dp.callback_query(F.data == "skip_exercise")
async def skip_exercise_callback(callback: types.CallbackQuery, state: FSMContext):
    """Skip current exercise"""
    await callback.message.edit_text(
        "⏭️ Упражнение пропущено.",
        parse_mode="Markdown",
        reply_markup=get_back_to_menu_button()
    )
    await state.clear()
    await callback.answer()

@dp.message(TrainingStates.translation)
async def handle_phrase_exercise(message: types.Message, state: FSMContext):
    """Handle phrase exercise answer"""
    data = await state.get_data()
    exercise_type = data.get('exercise_type')
    
    if exercise_type == 'phrase':
        user_answer = message.text.strip()
        correct_answer = data.get('correct_answer', '').lower()
        
        if user_answer.lower() == correct_answer.lower():
            await message.answer("✅ Правильно! Отлично!")
            # Add XP
            db.add_xp(message.from_user.id, XP_PER_CORRECT_ANSWER, "phrase_exercise")
        else:
            await message.answer(f"❌ Неправильно. Правильный ответ: *{correct_answer}*", parse_mode="Markdown")
        
        await state.clear()
        await message.answer(
            "Выберите следующее действие:",
            reply_markup=get_training_modes_menu()
        )

@dp.callback_query(F.data.startswith("idiom_"))
async def idiom_exercise_answer_callback(callback: types.CallbackQuery, state: FSMContext):
    """Handle idiom exercise answer"""
    user_id = callback.from_user.id
    data_parts = callback.data.split("_")
    
    if len(data_parts) < 3:
        await callback.answer("Ошибка", show_alert=True)
        return
    
    try:
        selected_index = int(data_parts[-1])
        idiom_id = int(data_parts[1])
    except (ValueError, IndexError):
        await callback.answer("Ошибка", show_alert=True)
        return
    
    data = await state.get_data()
    correct_index = data.get('correct_index')
    
    is_correct = selected_index == correct_index
    
    if is_correct:
        await callback.answer("✅ Правильно!")
        db.add_xp(user_id, XP_PER_CORRECT_ANSWER, "idiom_exercise")
    else:
        await callback.answer("❌ Неправильно")
    
    # Get idiom for feedback
    idioms = db.get_idioms(limit=100)
    idiom = next((i for i in idioms if i.get('id') == idiom_id), None)
    
    if idiom:
        feedback = f"{'✅ Правильно!' if is_correct else '❌ Неправильно'}\n\n"
        feedback += f"💬 *{idiom.get('idiom', '')}*\n"
        feedback += f"🇷🇺 {idiom.get('translation', '')}\n"
        feedback += f"💡 {idiom.get('meaning', '')}"
        
        await callback.message.edit_text(
            feedback,
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_button()
        )
    
    await state.clear()

@dp.callback_query(F.data == "training_translation")
async def training_translation_callback(callback: types.CallbackQuery):
    """Translation training - select direction"""
    await callback.message.edit_text(
        "🔄 *Тренировка Перевода*\n\nВыберите направление перевода:",
        parse_mode="Markdown",
        reply_markup=get_translation_direction_menu()
    )
    await callback.answer()

@dp.callback_query(F.data == "skip_exercise")
async def skip_exercise_callback(callback: types.CallbackQuery, state: FSMContext):
    """Skip current exercise"""
    await callback.message.edit_text(
        "⏭️ Упражнение пропущено.",
        parse_mode="Markdown",
        reply_markup=get_back_to_menu_button()
    )
    await state.clear()
    await callback.answer()

@dp.message(TrainingStates.translation)
async def handle_phrase_exercise(message: types.Message, state: FSMContext):
    """Handle phrase exercise answer"""
    data = await state.get_data()
    exercise_type = data.get('exercise_type')
    
    if exercise_type == 'phrase':
        user_answer = message.text.strip()
        correct_answer = data.get('correct_answer', '').lower()
        
        if user_answer.lower() == correct_answer.lower():
            await message.answer("✅ Правильно! Отлично!")
            # Add XP
            db.add_xp(message.from_user.id, XP_PER_CORRECT_ANSWER, "phrase_exercise")
        else:
            await message.answer(f"❌ Неправильно. Правильный ответ: *{correct_answer}*", parse_mode="Markdown")
        
        await state.clear()
        await message.answer(
            "Выберите следующее действие:",
            reply_markup=get_training_modes_menu()
        )

@dp.callback_query(F.data.startswith("trans_"))
async def translation_training_callback(callback: types.CallbackQuery, state: FSMContext):
    """Start translation training"""
    user_id = callback.from_user.id
    direction = callback.data.split("_")[1] + "_" + callback.data.split("_")[2]  # ru_en or en_ru
    
    # Get words for user
    user = db.get_user(user_id)
    if not user:
        await callback.answer("Ошибка: пользователь не найден", show_alert=True)
        return
    
    user_level = user.get('current_level', 'A1')
    category = user.get('preferred_category')
    
    # Get words ONLY at user's exact level (not below)
    # Get all words and filter by exact level
    all_words = db.get_vocabulary(category=category if category else None)
    words = []
    for word in all_words:
        word_level = word.get('cefr_level', 'A1')
        # Include ONLY words at user's exact level
        if word_level == user_level:
            words.append(word)
    
    if not words:
        words = db.get_vocabulary()
    
    if not words:
        await callback.message.edit_text(
            "❌ Не найдено слов для тренировки. Попробуйте изменить уровень или категорию в настройках.",
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_button()
        )
        await callback.answer()
        return
    
    # Select random word
    word = random.choice(words)
    translations = word.get('translations', {})
    ru_translation = translations.get('ru', '')
    
    # Generate wrong options
    other_words = [w for w in words if w['id'] != word['id']]
    wrong_options = random.sample(other_words, min(3, len(other_words)))
    wrong_translations = [w.get('translations', {}).get('ru', '') for w in wrong_options]
    
    # Create question
    if direction == "ru_en":
        question_text = f"🔄 *Переведите на английский:*\n\n*{ru_translation}*"
        correct_answer = word['word']
        options = [correct_answer] + [w['word'] for w in wrong_options]
    else:  # en_ru
        question_text = f"🔄 *Переведите на русский:*\n\n*{word['word']}* {word.get('transcription', '')}"
        correct_answer = ru_translation
        options = [correct_answer] + wrong_translations
    
    random.shuffle(options)
    correct_index = options.index(correct_answer)
    
    await state.set_state(TrainingStates.translation)
    await state.update_data(
        word_id=word['id'],
        correct_index=correct_index,
        direction=direction,
        question_type="translation"
    )
    
    await callback.message.edit_text(
        question_text,
        parse_mode="Markdown",
        reply_markup=get_answer_options(options, correct_index, f"trans_{word['id']}")
    )
    await callback.answer()

@dp.callback_query(F.data.startswith("answer_trans_"))
async def translation_answer_callback(callback: types.CallbackQuery, state: FSMContext):
    """Handle translation answer"""
    user_id = callback.from_user.id
    data_parts = callback.data.split("_")
    word_id = int(data_parts[2])
    selected_index = int(data_parts[3])
    correct_index = int(data_parts[4])
    
    data = await state.get_data()
    stored_correct = data.get('correct_index')
    
    is_correct = selected_index == stored_correct
    
    # Get word for feedback
    word = db.get_word_by_id(word_id)
    
    if is_correct:
        # Update progress
        db.update_word_progress(user_id, word_id, QUALITY_GOOD)
        feedback = f"✅ *Правильно!*\n\n📖 {word['word']} {word.get('transcription', '')}\n🇷🇺 {word.get('translations', {}).get('ru', '')}"
    else:
        correct_answer = word.get('translations', {}).get('ru', '') if data.get('direction') == 'ru_en' else word['word']
        feedback = f"❌ *Неправильно*\n\nПравильный ответ: *{correct_answer}*\n\n📖 {word['word']} {word.get('transcription', '')}\n🇷🇺 {word.get('translations', {}).get('ru', '')}"
    
    await callback.message.edit_text(
        feedback,
        parse_mode="Markdown",
        reply_markup=get_next_training_button()
    )
    await callback.answer("Правильно!" if is_correct else "Неправильно")
    
    await state.update_data(last_word_id=word_id)

@dp.callback_query(F.data == "training_listening")
async def training_listening_callback(callback: types.CallbackQuery, state: FSMContext):
    """Listening training with real audio"""
    user_id = callback.from_user.id
    
    if not db.has_completed_level_test(user_id):
        await callback.answer("Сначала пройдите тест уровня!", show_alert=True)
        await callback.message.edit_text(
            BotMessages.ERROR_NO_LEVEL_TEST,
            parse_mode="Markdown",
            reply_markup=get_welcome_menu()
        )
        return
    
    # Get words for user
    user = db.get_user(user_id)
    if not user:
        await callback.answer("Ошибка: пользователь не найден", show_alert=True)
        return
    
    user_level = user.get('current_level', 'A1')
    category = user.get('preferred_category')
    
    # Get words ONLY at user's exact level (not below)
    all_words = db.get_vocabulary(category=category if category else None)
    words = [w for w in all_words if w.get('cefr_level', 'A1') == user_level]
    
    if not words:
        await callback.message.edit_text(
            "❌ Не найдено слов для тренировки.",
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_button()
        )
        await callback.answer()
        return
    
    word = random.choice(words)
    translations = parse_json_field(word.get('translations', {}))
    ru_translation = translations.get('ru', '')
    
    # Generate options
    other_words = [w for w in words if w['id'] != word['id']]
    wrong_options = random.sample(other_words, min(3, len(other_words)))
    wrong_translations = [
        parse_json_field(w.get('translations', {})).get('ru', '') 
        for w in wrong_options
    ]
    
    options = [ru_translation] + wrong_translations
    random.shuffle(options)
    correct_index = options.index(ru_translation)
    
    await state.set_state(TrainingStates.listening)
    await state.update_data(
        word_id=word['id'],
        correct_index=correct_index,
        question_type="listening",
        word_text=word['word']
    )
    
    # Generate and send audio - try multiple methods
    audio_file_path = None
    audio_bytes = None
    try:
        # First try: Generate audio bytes directly
        logger.info(f"🎵 [AUDIO] Starting audio generation for word: '{word['word']}'")
        audio_bytes = generate_audio_bytes(word['word'], lang='en', slow=False)
        
        if audio_bytes:
            logger.info(f"✅ [AUDIO] Audio bytes generated successfully for word: '{word['word']}'")
            audio_bytes.seek(0)
            audio_data = audio_bytes.read()
            
            if audio_data and len(audio_data) > 0:
                logger.info(f"Generated audio bytes: {len(audio_data)} bytes")
                
                # Try sending with BufferedInputFile first (simpler, faster)
                # Use send_audio instead of send_voice because Telegram requires OGG for voice messages
                # but send_audio works with MP3 and will display as playable audio
                try:
                    # Send as audio file (works with MP3)
                    await callback.message.answer_audio(
                        audio=BufferedInputFile(
                            file=audio_data,
                            filename=f"{word['word']}.mp3"
                        ),
                        caption="🎧 Аудирование\n\nПрослушайте слово и выберите правильный перевод:",
                        title=word['word']
                    )
                    logger.info(f"✅ Audio sent successfully using BufferedInputFile for word: {word['word']}")
                    
                    # Send question with options
                    await callback.message.edit_text(
                        f"🎧 *Аудирование*\n\nВыберите правильный перевод услышанного слова:",
                        parse_mode="Markdown",
                        reply_markup=get_listening_buttons(word['id'], options, correct_index)
                    )
                    
                    await callback.answer()
                    return
                except Exception as e1:
                    logger.warning(f"BufferedInputFile failed: {e1}, trying FSInputFile")
                    # Fallback: Save to file and use FSInputFile
                    audio_file_path = generate_audio_file(word['word'], lang='en', slow=False, format='mp3')
                    
                    if audio_file_path and os.path.exists(audio_file_path):
                        file_size = os.path.getsize(audio_file_path)
                        if file_size > 0:
                            # Use send_audio instead of send_voice (works with MP3)
                            try:
                                await callback.message.answer_audio(
                                    audio=FSInputFile(audio_file_path, filename=f"{word['word']}.mp3"),
                                    caption="🎧 Аудирование\n\nПрослушайте слово и выберите правильный перевод:",
                                    title=word['word']
                                )
                                logger.info(f"✅ Audio sent successfully using FSInputFile for word: {word['word']}")
                            except Exception as e2:
                                logger.error(f"FSInputFile failed: {e2}")
                                raise e2
                            
                            # Schedule cleanup
                            temp_file_for_cleanup = audio_file_path
                            async def delayed_cleanup():
                                await asyncio.sleep(5)
                                cleanup_temp_file(temp_file_for_cleanup)
                            asyncio.create_task(delayed_cleanup())
                            
                            # Send question with options
                            await callback.message.edit_text(
                                f"🎧 *Аудирование*\n\nВыберите правильный перевод услышанного слова:",
                                parse_mode="Markdown",
                                reply_markup=get_listening_buttons(word['id'], options, correct_index)
                            )
                            
                            await callback.answer()
                            return
                    else:
                        raise ValueError("Failed to generate audio file")
            else:
                raise ValueError("Empty audio data")
        else:
            raise ValueError("Failed to generate audio bytes")
            
    except Exception as e:
        logger.error(f"Error sending voice message: {e}", exc_info=True)
        # Clean up temp file if exists
        if audio_file_path:
            cleanup_temp_file(audio_file_path)
        
        # Fallback to text-only version
        try:
            await callback.message.edit_text(
                f"🎧 *Аудирование*\n\n⚠️ Не удалось отправить аудио. Представьте, что вы услышали слово:\n*{word['word']}* {word.get('transcription', '')}\n\nВыберите правильный перевод:",
                parse_mode="Markdown",
                reply_markup=get_answer_options(options, correct_index, f"listen_{word['id']}")
            )
        except Exception as e2:
            logger.error(f"Error in fallback: {e2}", exc_info=True)
            await callback.message.answer(
                f"🎧 Аудирование\n\n⚠️ Не удалось отправить аудио. Представьте, что вы услышали слово:\n{word['word']} {word.get('transcription', '')}\n\nВыберите правильный перевод:",
                reply_markup=get_answer_options(options, correct_index, f"listen_{word['id']}")
            )
        
        # Answer callback in fallback case
        await callback.answer()

@dp.callback_query(F.data.startswith("answer_listen_"))
async def listening_answer_callback(callback: types.CallbackQuery, state: FSMContext):
    """Handle listening answer"""
    user_id = callback.from_user.id
    data_parts = callback.data.split("_")
    
    if len(data_parts) < 5:
        await callback.answer("Ошибка: неверный формат данных", show_alert=True)
        return
    
    try:
        word_id = int(data_parts[2])
        selected_index = int(data_parts[3])
        correct_index = int(data_parts[4])
    except (ValueError, IndexError):
        await callback.answer("Ошибка: неверные данные", show_alert=True)
        return
    
    data = await state.get_data()
    stored_correct = data.get('correct_index')
    
    is_correct = selected_index == stored_correct
    
    word = db.get_word_by_id(word_id)
    if not word:
        await callback.answer("Ошибка: слово не найдено", show_alert=True)
        return
    
    translations = parse_json_field(word.get('translations', {}))
    ru_translation = translations.get('ru', '')
    
    if is_correct:
        db.update_word_progress(user_id, word_id, QUALITY_GOOD)
        feedback = f"✅ *Правильно!*\n\n📖 *{word['word']}* {word.get('transcription', '')}\n🇷🇺 {ru_translation}"
    else:
        feedback = f"❌ *Неправильно*\n\nПравильный ответ: *{ru_translation}*\n\n📖 *{word['word']}* {word.get('transcription', '')}\n🇷🇺 {ru_translation}"
    
    await callback.message.edit_text(
        escape_markdown(feedback),
        parse_mode="Markdown",
        reply_markup=get_next_training_button()
    )
    await callback.answer("Правильно!" if is_correct else "Неправильно")
    await state.update_data(last_word_id=word_id)

@dp.callback_query(F.data.startswith("repeat_audio_"))
async def repeat_audio_callback(callback: types.CallbackQuery, state: FSMContext):
    """Repeat audio for listening training"""
    data_parts = callback.data.split("_")
    
    if len(data_parts) < 3:
        await callback.answer("Ошибка", show_alert=True)
        return
    
    try:
        word_id = int(data_parts[2])
    except ValueError:
        await callback.answer("Ошибка", show_alert=True)
        return
    
    # Get word from state or database
    data = await state.get_data()
    word_text = data.get('word_text')
    
    if not word_text:
        word = db.get_word_by_id(word_id)
        if word:
            word_text = word.get('word')
    
    if not word_text:
        await callback.answer("Ошибка: слово не найдено", show_alert=True)
        return
    
    # Generate and send audio again - try BufferedInputFile first
    audio_bytes = None
    audio_file_path = None
    try:
        # Try BufferedInputFile first (simpler)
        audio_bytes = generate_audio_bytes(word_text, lang='en', slow=False)
        
        if audio_bytes:
            audio_bytes.seek(0)
            audio_data = audio_bytes.read()
            
            if audio_data and len(audio_data) > 0:
                # Use send_audio instead of send_voice (works with MP3)
                try:
                    await callback.message.answer_audio(
                        audio=BufferedInputFile(
                            file=audio_data,
                            filename=f"{word_text}.mp3"
                        ),
                        caption="🔊 Повторное прослушивание:",
                        title=word_text
                    )
                    await callback.answer("🔊 Аудио отправлено")
                    logger.info(f"✅ Repeat audio sent successfully using BufferedInputFile for word: {word_text}")
                    return
                except Exception as e1:
                    logger.warning(f"BufferedInputFile failed: {e1}, trying FSInputFile")
                    # Fallback to file method
                    audio_file_path = generate_audio_file(word_text, lang='en', slow=False, format='mp3')
                    
                    if audio_file_path and os.path.exists(audio_file_path):
                        file_size = os.path.getsize(audio_file_path)
                        if file_size > 0:
                            # Use send_audio instead of send_voice (works with MP3)
                            try:
                                await callback.message.answer_audio(
                                    audio=FSInputFile(audio_file_path, filename=f"{word_text}.mp3"),
                                    caption="🔊 Повторное прослушивание:",
                                    title=word_text
                                )
                                logger.info(f"✅ Repeat audio sent successfully using FSInputFile for word: {word_text}")
                            except Exception as e2:
                                logger.error(f"FSInputFile failed: {e2}")
                                raise e2
                            
                            # Schedule delayed cleanup
                            temp_file_for_cleanup = audio_file_path
                            async def delayed_cleanup():
                                await asyncio.sleep(5)
                                cleanup_temp_file(temp_file_for_cleanup)
                            asyncio.create_task(delayed_cleanup())
                            
                            await callback.answer("🔊 Аудио отправлено")
                            return
                    else:
                        raise ValueError("Failed to generate audio file")
            else:
                raise ValueError("Empty audio data")
        else:
            raise ValueError("Failed to generate audio bytes")
                
    except Exception as e:
        logger.error(f"Error sending repeat audio: {e}", exc_info=True)
        logger.error(f"Exception details: {type(e).__name__}: {str(e)}", exc_info=True)
        if audio_file_path:
            cleanup_temp_file(audio_file_path)
        await callback.answer("Ошибка отправки аудио", show_alert=True)

@dp.callback_query(F.data == "training_sentence")
async def training_sentence_callback(callback: types.CallbackQuery, state: FSMContext):
    """Sentence building training"""
    user_id = callback.from_user.id
    
    user = db.get_user(user_id)
    if not user:
        await callback.answer("Ошибка: пользователь не найден", show_alert=True)
        return
    
    user_level = user.get('current_level', 'A1')
    
    # Get words ONLY at user's exact level (not below)
    all_words = db.get_vocabulary()
    words = []
    for word in all_words:
        word_level = word.get('cefr_level', 'A1')
        # Include ONLY words at user's exact level
        if word_level == user_level:
            words.append(word)
    
    if len(words) < 4:
        await callback.message.edit_text(
            "❌ Недостаточно слов для составления предложений. Изучите больше слов!",
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_button()
        )
        await callback.answer()
        return
    
    # Get a word with examples
    words_with_examples = [w for w in words if w.get('examples')]
    if not words_with_examples:
        words_with_examples = words
    
    word = random.choice(words_with_examples)
    examples = word.get('examples', [])
    
    if not examples:
        await callback.message.edit_text(
            f"📝 *Составление фраз*\n\nСлово: *{word['word']}*\n\nПопробуйте составить предложение с этим словом!",
            parse_mode="Markdown",
            reply_markup=get_back_to_menu_button()
        )
        await callback.answer()
        return
    
    example = random.choice(examples)
    example_en = example.get('en', '')
    example_ru = example.get('ru', '')
    
    # Split sentence into words and shuffle
    words_list = example_en.split()
    # Remove punctuation for shuffling
    words_clean = [w.strip('.,!?;:') for w in words_list]
    shuffled = words_clean.copy()
    random.shuffle(shuffled)
    
    await state.set_state(TrainingStates.sentence)
    await state.update_data(
        word_id=word['id'],
        correct_sentence=example_en,
        correct_order=list(range(len(words_clean))),
        question_type="sentence"
    )
    
    await callback.message.edit_text(
        f"📝 *Составление фраз*\n\nПеревод: *{example_ru}*\n\nСоставьте правильное предложение из слов:\n\n{' | '.join(shuffled)}",
        parse_mode="Markdown",
        reply_markup=get_back_to_menu_button()
    )
    await callback.answer("Эта функция требует ввода текста. Используйте примеры из карточек слов для практики!")

@dp.callback_query(F.data == "next_training")
async def next_training_callback(callback: types.CallbackQuery, state: FSMContext):
    """Continue to next training question"""
    data = await state.get_data()
    question_type = data.get('question_type')
    
    if question_type == "translation":
        direction = data.get('direction', 'ru_en')
        # Simulate callback with direction
        fake_callback = types.CallbackQuery(
            id=callback.id,
            from_user=callback.from_user,
            message=callback.message,
            chat_instance=callback.chat_instance,
            data=f"trans_{direction}"
        )
        await translation_training_callback(fake_callback, state)
    elif question_type == "listening":
        await training_listening_callback(callback, state)
    else:
        await callback.message.edit_text(
            "🏠 *Главное меню*\n\nВыберите действие:",
            parse_mode="Markdown",
            reply_markup=get_main_menu()
        )
        await state.clear()
    
    await callback.answer()

@dp.callback_query(F.data.startswith("answer_level_"))
async def level_test_answer_callback(callback: types.CallbackQuery, state: FSMContext):
    """Handle level test answer - optimized for speed"""
    user_id = callback.from_user.id
    
    # Answer callback IMMEDIATELY to remove loading indicator
    await callback.answer()
    
    data_parts = callback.data.split("_")
    
    # Validate callback data format
    if len(data_parts) < 5:
        await callback.message.answer("❌ Ошибка: неверный формат данных", show_alert=True)
        logger.error(f"Invalid callback_data format: {callback.data}")
        return
    
    try:
        question_index = int(data_parts[2])
        selected_index = int(data_parts[3])
        correct_index = int(data_parts[4])
    except (ValueError, IndexError) as e:
        await callback.message.answer("❌ Ошибка: неверные данные", show_alert=True)
        logger.error(f"Error parsing callback_data: {e}, data: {callback.data}")
        return
    
    # Get state data once
    data = await state.get_data()
    questions = data.get('questions', [])
    current_question = data.get('current_question', 0)
    scores_by_level = data.get('scores_by_level', {})
    
    # Validate questions list
    if not questions:
        await callback.message.answer("❌ Ошибка: вопросы не найдены", show_alert=True)
        logger.error("Questions list is empty")
        return
    
    # Validate question index
    if question_index >= len(questions) or question_index < 0:
        await callback.message.answer("❌ Ошибка: вопрос не найден", show_alert=True)
        logger.error(f"Question index {question_index} out of range (0-{len(questions)-1})")
        return
    
    # Check if question_index matches current_question (prevent old clicks)
    if question_index != current_question:
        await callback.message.answer("⚠️ Этот вопрос уже пройден", show_alert=True)
        logger.warning(f"Question index mismatch: {question_index} != {current_question}")
        return
    
    question = questions[question_index]
    is_correct = selected_index == correct_index
    question_level = question['level']
    
    # Get correct answer from CURRENT question
    current_correct_index = question['correct']
    current_correct_answer = question['options'][current_correct_index]
    correct_answer_text = escape_markdown(str(current_correct_answer))
    feedback_icon = "✅" if is_correct else "❌"
    feedback_text = f"{feedback_icon} {'Правильно!' if is_correct else f'Неправильно. Правильный ответ: {correct_answer_text}'}"
    
    # Update scores
    if question_level not in scores_by_level:
        scores_by_level[question_level] = [0, 0]
    
    scores_by_level[question_level][1] += 1  # Total
    if is_correct:
        scores_by_level[question_level][0] += 1  # Correct
    
    # Move to next question
    current_question += 1
    
    if current_question < len(questions):
        # Show next question immediately with feedback
        next_question = questions[current_question]
        question_num = current_question + 1
        total_questions = len(questions)
        
        # Escape Markdown special characters
        next_question_text = escape_markdown(next_question['question'])
        
        # Update state
        await state.update_data(
            current_question=current_question,
            scores_by_level=scores_by_level
        )
        
        # Show next question with feedback immediately
        try:
            await callback.message.edit_text(
                f"{feedback_text}\n\n📈 *Тест уровня CEFR*\n\nВопрос {question_num}/{total_questions}\n\n{next_question_text}",
                parse_mode="Markdown",
                reply_markup=get_answer_options(next_question['options'], next_question['correct'], f"level_{current_question}")
            )
        except Exception as e:
            logger.error(f"Error editing message in answer callback: {e}", exc_info=True)
            # Try without Markdown
            try:
                await callback.message.edit_text(
                    f"{feedback_text}\n\n📈 Тест уровня CEFR\n\nВопрос {question_num}/{total_questions}\n\n{next_question['question']}",
                    reply_markup=get_answer_options(next_question['options'], next_question['correct'], f"level_{current_question}")
                )
            except Exception as e2:
                logger.error(f"Error sending message without Markdown: {e2}")
                await callback.message.answer(
                    f"{feedback_text}\n\n📈 Тест уровня CEFR\n\nВопрос {question_num}/{total_questions}\n\n{next_question['question']}",
                    reply_markup=get_answer_options(next_question['options'], next_question['correct'], f"level_{current_question}")
                )
    else:
        # Test completed - calculate level
        calculated_level = calculate_level_from_score(scores_by_level)
        
        # Update user level and mark test as completed (non-blocking)
        db.update_user_level(user_id, calculated_level, test_completed=True)
        
        level_name = CEFR_LEVELS.get(calculated_level, 'Unknown')
        
        # Calculate total score
        total_correct = sum(scores[0] for scores in scores_by_level.values())
        total_questions_count = sum(scores[1] for scores in scores_by_level.values())
        percentage = (total_correct / total_questions_count * 100) if total_questions_count > 0 else 0
        
        # Build results message using utility function
        results_text = format_level_test_results(
            calculated_level, level_name, scores_by_level,
            total_correct, total_questions_count, percentage
        )
        
        await callback.message.edit_text(
            results_text,
            parse_mode="Markdown",
            reply_markup=get_main_menu()  # Show main menu after test completion
        )
        await state.clear()

# Daily word scheduler
async def send_daily_word():
    """Send daily word to all active users"""
    # This would iterate through all users and send daily words
    # Implementation depends on your user base size
    logger.info("Daily word job executed")

# Notification reminders
async def send_daily_reminders():
    """Send daily reminders to users"""
    current_time = datetime.now().strftime("%H:%M")
    
    # Get users who want daily words reminder
    user_ids = db.get_users_for_reminder('daily_words', current_time)
    
    for user_id in user_ids:
        try:
            user = db.get_user(user_id)
            if not user:
                continue
            
            daily_count = db.get_daily_new_words_count(user_id)
            remaining = DAILY_WORD_LIMIT - daily_count
            
            if remaining > 0:
                message = f"⏰ *Напоминание*\n\nСегодня вы изучили {daily_count}/{DAILY_WORD_LIMIT} слов.\n\nОсталось {remaining} слов до дневного лимита!\n\nПродолжайте учиться! 💪"
                await bot.send_message(user_id, message, parse_mode="Markdown")
        except Exception as e:
            logger.error(f"Error sending reminder to user {user_id}: {e}")
    
    logger.info(f"Sent daily reminders to {len(user_ids)} users")

async def send_review_reminders():
    """Send review reminders to users"""
    current_time = datetime.now().strftime("%H:%M")
    
    user_ids = db.get_users_for_reminder('review', current_time)
    
    for user_id in user_ids:
        try:
            review_words = db.get_words_for_review(user_id, limit=5)
            if review_words:
                count = len(review_words)
                message = f"🔄 *Напоминание о повторении*\n\nУ вас есть {count} слов для повторения!\n\nПовторение помогает лучше запомнить слова."
                await bot.send_message(user_id, message, parse_mode="Markdown")
        except Exception as e:
            logger.error(f"Error sending review reminder to user {user_id}: {e}")
    
    logger.info(f"Sent review reminders to {len(user_ids)} users")

async def send_word_of_day_reminders():
    """Send word of day reminders"""
    current_time = datetime.now().strftime("%H:%M")
    
    user_ids = db.get_users_for_reminder('word_of_day', current_time)
    
    for user_id in user_ids:
        try:
            if not db.has_completed_level_test(user_id):
                continue
            
            # Get word of day
            user = db.get_user(user_id)
            user_level = user.get('current_level', 'A1') if user else 'A1'
            
            words = db.get_vocabulary(level=user_level, category=None)
            if words:
                word = random.choice(words)
                word_card = format_word_card(word, show_progress=False)
                
                message = f"📖 *Слово дня*\n\n{word_card}"
                await bot.send_message(user_id, message, parse_mode="Markdown")
        except Exception as e:
            logger.error(f"Error sending word of day to user {user_id}: {e}")
    
    logger.info(f"Sent word of day to {len(user_ids)} users")

# Bot startup with auto-restart
async def main():
    """Main function with auto-restart on errors"""
    global scheduler  # Объявляем scheduler как глобальную переменную
    max_restarts = 100  # Максимальное количество перезапусков (практически бесконечно)
    restart_count = 0
    restart_delay = 10  # Начальная задержка перед перезапуском (секунды)
    
    while restart_count < max_restarts:
        try:
            # Initialize database
            init_database()
            
            # Reinitialize scheduler for each restart attempt
            scheduler = AsyncIOScheduler()
            
            # Schedule daily word
            scheduler.add_job(
                send_daily_word,
                'interval',
                days=1,
                start_date=datetime.now() + timedelta(seconds=10)
            )
            
            # Schedule reminder jobs (check every hour)
            scheduler.add_job(
                send_daily_reminders,
                'interval',
                hours=1,
                start_date=datetime.now() + timedelta(seconds=10)
            )
            
            scheduler.add_job(
                send_review_reminders,
                'interval',
                hours=1,
                start_date=datetime.now() + timedelta(seconds=10)
            )
            
            scheduler.add_job(
                send_word_of_day_reminders,
                'interval',
                hours=1,
                start_date=datetime.now() + timedelta(seconds=10)
            )
            
            scheduler.start()
            
            logger.info(f"✅ Bot started successfully (attempt {restart_count + 1})")
            logger.info(f"📅 Bot will run continuously and restart automatically on errors")
            
            # Start polling - это блокирующая операция
            await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
            
        except KeyboardInterrupt:
            logger.info("🛑 Bot stopped by user (KeyboardInterrupt)")
            try:
                scheduler.shutdown()
            except:
                pass
            break
            
        except Exception as e:
            restart_count += 1
            logger.error(f"❌ Error in bot (attempt {restart_count}): {e}", exc_info=True)
            logger.error(f"📋 Exception type: {type(e).__name__}, Message: {str(e)}")
            
            # Остановить scheduler перед перезапуском
            try:
                scheduler.shutdown(wait=False)
            except:
                pass
            
            if restart_count < max_restarts:
                # Экспоненциальная задержка: 10, 20, 30, ... максимум 60 секунд
                wait_time = min(60, restart_delay * restart_count)
                logger.warning(f"🔄 Restarting bot in {wait_time} seconds... (attempt {restart_count + 1}/{max_restarts})")
                await asyncio.sleep(wait_time)
            else:
                logger.critical(f"🚨 Max restart attempts ({max_restarts}) reached. Bot stopped permanently.")
                logger.critical("💡 Please check logs and fix the issue manually.")
                break

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🛑 Bot process terminated by user")
    except Exception as e:
        logger.critical(f"💥 Fatal error in main process: {e}", exc_info=True)

