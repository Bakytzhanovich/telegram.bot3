"""
Keyboard layouts for NursEnglishBot 2.0
Modern, intuitive UI with native Telegram buttons
"""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from typing import List, Optional

def get_main_menu() -> InlineKeyboardMarkup:
    """Main menu with all primary functions"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📚 Изучать слова", callback_data="study_words"),
            InlineKeyboardButton(text="🔄 Повторить", callback_data="review_words")
        ],
        [
            InlineKeyboardButton(text="📖 Слово дня", callback_data="word_of_day"),
            InlineKeyboardButton(text="📝 Тест", callback_data="quiz")
        ],
        [
            InlineKeyboardButton(text="💬 Фразы", callback_data="phrases"),
            InlineKeyboardButton(text="🎭 Идиомы", callback_data="idioms")
        ],
        [
            InlineKeyboardButton(text="🤖 ИИ Чат", callback_data="ai_chat"),
            InlineKeyboardButton(text="📊 Прогресс", callback_data="progress")
        ],
        [
            InlineKeyboardButton(text="⚙️ Настройки", callback_data="settings")
        ],
        [
            InlineKeyboardButton(text="💡 Рекомендации", callback_data="recommendations"),
            InlineKeyboardButton(text="📈 Аналитика", callback_data="analytics")
        ],
        [
            InlineKeyboardButton(text="🏆 Достижения", callback_data="achievements"),
            InlineKeyboardButton(text="📈 Рейтинг", callback_data="leaderboard")
        ],
        [
            InlineKeyboardButton(text="📈 Тест уровня", callback_data="level_test")
        ]
    ])
    return keyboard

def get_welcome_menu() -> InlineKeyboardMarkup:
    """Welcome menu for new users - must take level test first"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📈 Пройти тест уровня", callback_data="level_test")
        ],
        [
            InlineKeyboardButton(text="ℹ️ О боте", callback_data="about_bot")
        ]
    ])
    return keyboard

def get_settings_menu() -> InlineKeyboardMarkup:
    """Settings menu"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📂 Категория", callback_data="set_category"),
            InlineKeyboardButton(text="📊 Уровень", callback_data="set_level")
        ],
        [
            InlineKeyboardButton(text="🔔 Уведомления", callback_data="notification_settings")
        ],
        [
            InlineKeyboardButton(text="🎯 Цели", callback_data="goals_menu")
        ],
        [
            InlineKeyboardButton(text="👥 Друзья", callback_data="friends_menu")
        ],
        [
            InlineKeyboardButton(text="🔙 Главное меню", callback_data="main_menu")
        ]
    ])
    return keyboard

def get_category_menu() -> InlineKeyboardMarkup:
    """Category selection menu"""
    categories = [
        ("Общее", "general"),
        ("Бизнес", "business"),
        ("IT", "it"),
        ("Путешествия", "travel"),
        ("Академическое", "academic"),
        ("Медицина", "medical"),
        ("Юриспруденция", "legal")
    ]
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=name, callback_data=f"cat_{code}")]
        for name, code in categories
    ] + [
        [InlineKeyboardButton(text="🔙 Настройки", callback_data="settings")]
    ])
    return keyboard

def get_level_menu() -> InlineKeyboardMarkup:
    """CEFR level selection menu"""
    levels = [
        ("A1 - Начальный", "A1"),
        ("A2 - Элементарный", "A2"),
        ("B1 - Средний", "B1"),
        ("B2 - Выше среднего", "B2"),
        ("C1 - Продвинутый", "C1"),
        ("C2 - Профессиональный", "C2")
    ]
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=name, callback_data=f"level_{code}")]
        for name, code in levels
    ] + [
        [InlineKeyboardButton(text="🔙 Настройки", callback_data="settings")]
    ])
    return keyboard

def get_srs_quality_buttons(word_id: Optional[int] = None) -> InlineKeyboardMarkup:
    """Buttons for SRS quality rating
    
    Args:
        word_id: Optional word ID to include in callback data for fallback
    """
    if word_id:
        # Include word_id in callback data for fallback if state is lost
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="❌ Снова", callback_data=f"quality_0_{word_id}"),
                InlineKeyboardButton(text="😓 Сложно", callback_data=f"quality_1_{word_id}")
            ],
            [
                InlineKeyboardButton(text="✅ Хорошо", callback_data=f"quality_2_{word_id}"),
                InlineKeyboardButton(text="🎯 Легко", callback_data=f"quality_3_{word_id}")
            ]
        ])
    else:
        # Legacy format without word_id
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="❌ Снова", callback_data="quality_0"),
                InlineKeyboardButton(text="😓 Сложно", callback_data="quality_1")
            ],
            [
                InlineKeyboardButton(text="✅ Хорошо", callback_data="quality_2"),
                InlineKeyboardButton(text="🎯 Легко", callback_data="quality_3")
            ]
        ])
    return keyboard

def get_quiz_options(options: List[str], question_id: int) -> InlineKeyboardMarkup:
    """Quiz options keyboard"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=opt, callback_data=f"quiz_answer_{question_id}_{i}")]
        for i, opt in enumerate(options)
    ])
    return keyboard

def get_study_mode_menu() -> InlineKeyboardMarkup:
    """Study mode selection with hints"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🆕 Новые слова (до 20/день)", callback_data="study_new"),
            InlineKeyboardButton(text="🔄 Повторение (SRS)", callback_data="study_review")
        ],
        [
            InlineKeyboardButton(text="📝 Повторение с тестом", callback_data="review_test")
        ],
        [
            InlineKeyboardButton(text="ℹ️ Как это работает?", callback_data="study_help")
        ],
        [
            InlineKeyboardButton(text="🔙 Главное меню", callback_data="main_menu")
        ]
    ])
    return keyboard

def get_back_to_menu_button() -> InlineKeyboardMarkup:
    """Simple back to menu button"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Главное меню", callback_data="main_menu")]
    ])
    return keyboard

def get_training_modes_menu() -> InlineKeyboardMarkup:
    """Training modes selection menu"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🔄 Перевод", callback_data="training_translation"),
            InlineKeyboardButton(text="🎧 Аудирование", callback_data="training_listening")
        ],
        [
            InlineKeyboardButton(text="📝 Составление фраз", callback_data="training_sentence")
        ],
        [
            InlineKeyboardButton(text="💬 Фразы", callback_data="training_phrases"),
            InlineKeyboardButton(text="🎭 Идиомы", callback_data="training_idioms")
        ],
        [
            InlineKeyboardButton(text="🔙 Главное меню", callback_data="main_menu")
        ]
    ])
    return keyboard

def get_translation_direction_menu() -> InlineKeyboardMarkup:
    """Translation direction selection"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🇷🇺 → 🇬🇧 Русский → Английский", callback_data="trans_ru_en")
        ],
        [
            InlineKeyboardButton(text="🇬🇧 → 🇷🇺 Английский → Русский", callback_data="trans_en_ru")
        ],
        [
            InlineKeyboardButton(text="🔙 Режимы тренировки", callback_data="training_modes")
        ]
    ])
    return keyboard

def get_answer_options(options: List[str], correct_index: int, question_id: str) -> InlineKeyboardMarkup:
    """Answer options for quiz/training"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"{chr(65+i)}. {opt}", callback_data=f"answer_{question_id}_{i}_{correct_index}")]
        for i, opt in enumerate(options)
    ])
    return keyboard

def get_next_training_button() -> InlineKeyboardMarkup:
    """Next training question button"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="➡️ Следующий вопрос", callback_data="next_training"),
            InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")
        ]
    ])
    return keyboard

def get_listening_buttons(word_id: int, options: List[str], correct_index: int) -> InlineKeyboardMarkup:
    """Buttons for listening training with repeat audio option"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"{chr(65+i)}. {opt}", callback_data=f"answer_listen_{word_id}_{i}_{correct_index}")]
        for i, opt in enumerate(options)
    ] + [
        [InlineKeyboardButton(text="🔊 Произнести еще раз", callback_data=f"repeat_audio_{word_id}")]
    ])
    return keyboard

def get_chat_menu() -> InlineKeyboardMarkup:
    """Menu for AI chat"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="💬 Начать чат", callback_data="start_chat"),
            InlineKeyboardButton(text="📝 Выбрать тему", callback_data="select_chat_topic")
        ],
        [
            InlineKeyboardButton(text="⚙️ Настройки чата", callback_data="chat_settings"),
            InlineKeyboardButton(text="📜 История", callback_data="chat_history")
        ],
        [
            InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")
        ]
    ])
    return keyboard

def get_chat_topic_menu() -> InlineKeyboardMarkup:
    """Menu for selecting chat topic"""
    from ai_chat_config import CHAT_TOPICS
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🌍 Общие темы", callback_data="chat_topic_general"),
            InlineKeyboardButton(text="🏠 Повседневная жизнь", callback_data="chat_topic_daily_life")
        ],
        [
            InlineKeyboardButton(text="✈️ Путешествия", callback_data="chat_topic_travel"),
            InlineKeyboardButton(text="💼 Бизнес", callback_data="chat_topic_business")
        ],
        [
            InlineKeyboardButton(text="💻 Технологии", callback_data="chat_topic_technology"),
            InlineKeyboardButton(text="🎭 Культура", callback_data="chat_topic_culture")
        ],
        [
            InlineKeyboardButton(text="🍕 Еда", callback_data="chat_topic_food"),
            InlineKeyboardButton(text="⚽ Спорт", callback_data="chat_topic_sports")
        ],
        [
            InlineKeyboardButton(text="📚 Образование", callback_data="chat_topic_education"),
            InlineKeyboardButton(text="🏥 Здоровье", callback_data="chat_topic_health")
        ],
        [
            InlineKeyboardButton(text="🔙 Назад", callback_data="ai_chat")
        ]
    ])
    return keyboard

def get_chat_controls() -> InlineKeyboardMarkup:
    """Control buttons during chat"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🛑 Завершить чат", callback_data="end_chat"),
            InlineKeyboardButton(text="🔄 Новая тема", callback_data="select_chat_topic")
        ],
        [
            InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")
        ]
    ])
    return keyboard
