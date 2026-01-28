"""
Database schema for NursEnglishBot 2.0
Enhanced structure with SRS, CEFR levels, and comprehensive vocabulary
"""
import sqlite3
import json
from datetime import datetime, timedelta
from typing import Optional, List, Dict

# CEFR Levels mapping
CEFR_LEVELS = {
    "A1": "Beginner",
    "A2": "Elementary", 
    "B1": "Intermediate",
    "B2": "Upper-Intermediate",
    "C1": "Advanced",
    "C2": "Proficiency"
}

# Categories
CATEGORIES = ["general", "business", "it", "travel", "academic", "medical", "legal"]

# SRS Quality ratings
SRS_QUALITY = {
    "again": 0,  # Complete blackout
    "hard": 1,   # Incorrect response, but remembered
    "good": 2,   # Correct response with effort
    "easy": 3    # Perfect response, too easy
}

def init_database():
    """Initialize database with enhanced schema"""
    conn = sqlite3.connect('english_bot.db')
    # Enable WAL mode for better concurrency and performance
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA synchronous = NORMAL")
    conn.execute("PRAGMA cache_size = -64000")  # 64MB cache
    c = conn.cursor()
    
    # Users table - enhanced with CEFR levels and statistics
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (user_id INTEGER PRIMARY KEY,
                  username TEXT,
                  first_name TEXT,
                  current_level TEXT DEFAULT 'A1',
                  preferred_category TEXT DEFAULT 'general',
                  streak_days INTEGER DEFAULT 0,
                  last_active_date TEXT,
                  total_words_learned INTEGER DEFAULT 0,
                  total_reviews INTEGER DEFAULT 0,
                  correct_answers INTEGER DEFAULT 0,
                  total_answers INTEGER DEFAULT 0,
                  level_test_completed INTEGER DEFAULT 0,
                  created_at TEXT DEFAULT CURRENT_TIMESTAMP)''')
    
    # Add new columns to users table if they don't exist (for existing databases)
    new_user_columns = [
        ("level_test_completed", "INTEGER DEFAULT 0"),
        ("user_level", "INTEGER DEFAULT 1"),
        ("total_xp", "INTEGER DEFAULT 0"),
        ("current_xp", "INTEGER DEFAULT 0")
    ]
    
    for column_name, column_type in new_user_columns:
        try:
            c.execute(f"ALTER TABLE users ADD COLUMN {column_name} {column_type}")
        except sqlite3.OperationalError:
            pass  # Column already exists
    
    # Vocabulary table - comprehensive word cards
    c.execute('''CREATE TABLE IF NOT EXISTS vocabulary
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  word TEXT UNIQUE NOT NULL,
                  transcription TEXT,
                  audio_url TEXT,
                  part_of_speech TEXT,
                  cefr_level TEXT DEFAULT 'A1',
                  category TEXT DEFAULT 'general',
                  translations TEXT,
                  examples TEXT,
                  synonyms TEXT,
                  antonyms TEXT,
                  created_at TEXT DEFAULT CURRENT_TIMESTAMP)''')
    
    # User progress with SRS - tracks individual word learning
    c.execute('''CREATE TABLE IF NOT EXISTS user_word_progress
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER NOT NULL,
                  word_id INTEGER NOT NULL,
                  ease_factor REAL DEFAULT 2.5,
                  interval_days INTEGER DEFAULT 1,
                  repetitions INTEGER DEFAULT 0,
                  next_review_date TEXT,
                  last_review_date TEXT,
                  quality_history TEXT,
                  times_reviewed INTEGER DEFAULT 0,
                  times_correct INTEGER DEFAULT 0,
                  times_incorrect INTEGER DEFAULT 0,
                  is_learned BOOLEAN DEFAULT 0,
                  FOREIGN KEY (user_id) REFERENCES users(user_id),
                  FOREIGN KEY (word_id) REFERENCES vocabulary(id),
                  UNIQUE(user_id, word_id))''')
    
    # Daily statistics
    c.execute('''CREATE TABLE IF NOT EXISTS daily_stats
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER NOT NULL,
                  date TEXT NOT NULL,
                  words_studied INTEGER DEFAULT 0,
                  words_reviewed INTEGER DEFAULT 0,
                  new_words_studied INTEGER DEFAULT 0,
                  correct_answers INTEGER DEFAULT 0,
                  total_answers INTEGER DEFAULT 0,
                  study_time_minutes INTEGER DEFAULT 0,
                  FOREIGN KEY (user_id) REFERENCES users(user_id),
                  UNIQUE(user_id, date))''')
    
    # Add new_words_studied column if it doesn't exist (for existing databases)
    try:
        c.execute("ALTER TABLE daily_stats ADD COLUMN new_words_studied INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass  # Column already exists
    
    # Level tests - CEFR assessment questions
    c.execute('''CREATE TABLE IF NOT EXISTS level_tests
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  question TEXT NOT NULL,
                  question_type TEXT DEFAULT 'multiple_choice',
                  options TEXT,
                  correct_answer INTEGER,
                  cefr_level TEXT,
                  category TEXT,
                  explanation TEXT)''')
    
    # Quiz questions for practice
    c.execute('''CREATE TABLE IF NOT EXISTS quiz_questions
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  word_id INTEGER,
                  question_type TEXT DEFAULT 'translation',
                  question TEXT NOT NULL,
                  options TEXT,
                  correct_answer INTEGER,
                  cefr_level TEXT,
                  category TEXT,
                  FOREIGN KEY (word_id) REFERENCES vocabulary(id))''')
    
    # User achievements - gamification system
    c.execute('''CREATE TABLE IF NOT EXISTS user_achievements
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER NOT NULL,
                  achievement_type TEXT NOT NULL,
                  achievement_id TEXT NOT NULL,
                  unlocked_at TEXT DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (user_id) REFERENCES users(user_id),
                  UNIQUE(user_id, achievement_type, achievement_id))''')
    
    # User goals - personalization
    c.execute('''CREATE TABLE IF NOT EXISTS user_goals
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER NOT NULL,
                  goal_type TEXT NOT NULL,
                  target_value INTEGER NOT NULL,
                  current_value INTEGER DEFAULT 0,
                  deadline TEXT,
                  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                  completed_at TEXT,
                  FOREIGN KEY (user_id) REFERENCES users(user_id))''')
    
    # User friends - social features
    c.execute('''CREATE TABLE IF NOT EXISTS user_friends
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER NOT NULL,
                  friend_id INTEGER NOT NULL,
                  status TEXT DEFAULT 'pending',
                  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (user_id) REFERENCES users(user_id),
                  FOREIGN KEY (friend_id) REFERENCES users(user_id),
                  UNIQUE(user_id, friend_id),
                  CHECK(user_id != friend_id))''')
    
    # User notifications settings
    c.execute('''CREATE TABLE IF NOT EXISTS user_notifications
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER NOT NULL UNIQUE,
                  reminder_time TEXT DEFAULT '09:00',
                  daily_words_enabled INTEGER DEFAULT 1,
                  review_reminder_enabled INTEGER DEFAULT 1,
                  word_of_day_enabled INTEGER DEFAULT 1,
                  achievement_notifications INTEGER DEFAULT 1,
                  FOREIGN KEY (user_id) REFERENCES users(user_id))''')
    
    # Phrases and idioms - extended content
    c.execute('''CREATE TABLE IF NOT EXISTS phrases
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  phrase TEXT UNIQUE NOT NULL,
                  translation TEXT,
                  explanation TEXT,
                  examples TEXT,
                  cefr_level TEXT DEFAULT 'B1',
                  category TEXT DEFAULT 'general',
                  created_at TEXT DEFAULT CURRENT_TIMESTAMP)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS idioms
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  idiom TEXT UNIQUE NOT NULL,
                  translation TEXT,
                  meaning TEXT,
                  examples TEXT,
                  cefr_level TEXT DEFAULT 'B2',
                  category TEXT DEFAULT 'general',
                  created_at TEXT DEFAULT CURRENT_TIMESTAMP)''')
    
    # Weekly leaderboard cache
    c.execute('''CREATE TABLE IF NOT EXISTS weekly_leaderboard
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER NOT NULL,
                  week_start_date TEXT NOT NULL,
                  words_studied INTEGER DEFAULT 0,
                  xp_earned INTEGER DEFAULT 0,
                  rank INTEGER,
                  FOREIGN KEY (user_id) REFERENCES users(user_id),
                  UNIQUE(user_id, week_start_date))''')
    
    # Chat history for AI conversations
    c.execute('''CREATE TABLE IF NOT EXISTS chat_history
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER NOT NULL,
                  message TEXT NOT NULL,
                  response TEXT NOT NULL,
                  cefr_level TEXT,
                  topic TEXT,
                  errors_detected TEXT,
                  corrections TEXT,
                  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (user_id) REFERENCES users(user_id))''')
    
    # Create indexes for chat_history
    c.execute('''CREATE INDEX IF NOT EXISTS idx_chat_history_user_id 
                 ON chat_history(user_id)''')
    c.execute('''CREATE INDEX IF NOT EXISTS idx_chat_history_created_at 
                 ON chat_history(created_at DESC)''')
    
    # Insert sample vocabulary if empty
    c.execute("SELECT COUNT(*) FROM vocabulary")
    if c.fetchone()[0] == 0:
        sample_words = [
            {
                "word": "apple",
                "transcription": "/ˈæpl/",
                "part_of_speech": "noun",
                "cefr_level": "A1",
                "category": "general",
                "translations": json.dumps({"ru": "яблоко"}),
                "examples": json.dumps([
                    {"en": "She ate a red apple.", "ru": "Она съела красное яблоко."},
                    {"en": "An apple a day keeps the doctor away.", "ru": "Яблоко в день - и доктор не нужен."}
                ]),
                "synonyms": json.dumps([]),
                "antonyms": json.dumps([])
            },
            {
                "word": "strategy",
                "transcription": "/ˈstrætədʒi/",
                "part_of_speech": "noun",
                "cefr_level": "B2",
                "category": "business",
                "translations": json.dumps({"ru": "стратегия"}),
                "examples": json.dumps([
                    {"en": "The company developed a new business strategy.", "ru": "Компания разработала новую бизнес-стратегию."},
                    {"en": "We need a long-term strategy for growth.", "ru": "Нам нужна долгосрочная стратегия роста."}
                ]),
                "synonyms": json.dumps(["plan", "approach", "tactic"]),
                "antonyms": json.dumps([])
            },
            {
                "word": "ubiquitous",
                "transcription": "/juːˈbɪkwɪtəs/",
                "part_of_speech": "adjective",
                "cefr_level": "C1",
                "category": "general",
                "translations": json.dumps({"ru": "повсеместный, вездесущий"}),
                "examples": json.dumps([
                    {"en": "Smartphones are ubiquitous nowadays.", "ru": "Смартфоны повсеместны в наши дни."},
                    {"en": "The internet has become ubiquitous in modern life.", "ru": "Интернет стал повсеместным в современной жизни."}
                ]),
                "synonyms": json.dumps(["widespread", "omnipresent", "everywhere"]),
                "antonyms": json.dumps(["rare", "scarce"])
            },
            {
                "word": "serendipity",
                "transcription": "/ˌserənˈdɪpəti/",
                "part_of_speech": "noun",
                "cefr_level": "C2",
                "category": "general",
                "translations": json.dumps({"ru": "счастливая случайность"}),
                "examples": json.dumps([
                    {"en": "Finding a good book by accident is a serendipity.", "ru": "Найти хорошую книгу случайно - это счастливая случайность."},
                    {"en": "Their meeting was pure serendipity.", "ru": "Их встреча была чистой случайностью."}
                ]),
                "synonyms": json.dumps(["luck", "chance", "fortune"]),
                "antonyms": json.dumps([])
            }
        ]
        
        for word_data in sample_words:
            c.execute('''INSERT INTO vocabulary 
                         (word, transcription, part_of_speech, cefr_level, category, translations, examples, synonyms, antonyms)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                      (word_data["word"], word_data["transcription"], word_data["part_of_speech"],
                       word_data["cefr_level"], word_data["category"], word_data["translations"],
                       word_data["examples"], word_data["synonyms"], word_data["antonyms"]))
    
    # Create indexes for better performance
    indexes = [
        "CREATE INDEX IF NOT EXISTS idx_vocabulary_level ON vocabulary(cefr_level)",
        "CREATE INDEX IF NOT EXISTS idx_vocabulary_category ON vocabulary(category)",
        "CREATE INDEX IF NOT EXISTS idx_vocabulary_level_category ON vocabulary(cefr_level, category)",
        "CREATE INDEX IF NOT EXISTS idx_vocabulary_word ON vocabulary(word)",  # For fast word lookup
        "CREATE INDEX IF NOT EXISTS idx_vocabulary_word_lower ON vocabulary(LOWER(word))",  # Case-insensitive lookup
        "CREATE INDEX IF NOT EXISTS idx_user_progress_user_id ON user_word_progress(user_id)",
        "CREATE INDEX IF NOT EXISTS idx_user_progress_word_id ON user_word_progress(word_id)",
        "CREATE INDEX IF NOT EXISTS idx_user_progress_next_review ON user_word_progress(next_review_date)",
        "CREATE INDEX IF NOT EXISTS idx_user_progress_user_learned ON user_word_progress(user_id, is_learned)",
        "CREATE INDEX IF NOT EXISTS idx_user_progress_user_word ON user_word_progress(user_id, word_id)",  # Composite for faster lookups
        "CREATE INDEX IF NOT EXISTS idx_daily_stats_user_date ON daily_stats(user_id, date)",
        "CREATE INDEX IF NOT EXISTS idx_users_level ON users(current_level)",
        "CREATE INDEX IF NOT EXISTS idx_users_test_completed ON users(level_test_completed)",
        "CREATE INDEX IF NOT EXISTS idx_users_xp ON users(total_xp)",
        "CREATE INDEX IF NOT EXISTS idx_user_achievements_user ON user_achievements(user_id)",
        "CREATE INDEX IF NOT EXISTS idx_user_goals_user ON user_goals(user_id)",
        "CREATE INDEX IF NOT EXISTS idx_user_friends_user ON user_friends(user_id)",
        "CREATE INDEX IF NOT EXISTS idx_user_friends_friend ON user_friends(friend_id)",
        "CREATE INDEX IF NOT EXISTS idx_user_friends_status ON user_friends(status)",
        "CREATE INDEX IF NOT EXISTS idx_weekly_leaderboard_week ON weekly_leaderboard(week_start_date)",
        "CREATE INDEX IF NOT EXISTS idx_weekly_leaderboard_rank ON weekly_leaderboard(week_start_date, rank)"
    ]
    
    for index_sql in indexes:
        try:
            c.execute(index_sql)
        except sqlite3.OperationalError as e:
            # Index might already exist, skip
            pass
    
    conn.commit()
    conn.close()
    print("Database initialized successfully with indexes!")

if __name__ == "__main__":
    init_database()

