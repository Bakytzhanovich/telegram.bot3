"""
Database operations for NursEnglishBot 2.0
Optimized with caching and connection pooling
"""
import sqlite3
import json
import logging
from datetime import datetime, timedelta
from typing import Optional, List, Dict
from functools import lru_cache
from srs import SRSAlgorithm, QUALITY_GOOD

logger = logging.getLogger(__name__)

class DatabaseOperations:
    """Handles all database operations with optimizations"""
    
    def __init__(self, db_path: str = 'english_bot.db'):
        self.db_path = db_path
        self._vocabulary_cache = None
        self._vocabulary_cache_time = None
        self._cache_ttl = 300  # Cache vocabulary for 5 minutes
    
    def _get_connection(self):
        """Get database connection with optimizations"""
        conn = sqlite3.connect(self.db_path, timeout=10.0)
        # Enable WAL mode for better concurrency
        conn.execute("PRAGMA journal_mode = WAL")
        conn.execute("PRAGMA busy_timeout = 5000")  # 5 seconds timeout
        conn.execute("PRAGMA synchronous = NORMAL")  # Balance between speed and safety
        conn.execute("PRAGMA cache_size = -64000")  # 64MB cache
        conn.execute("PRAGMA temp_store = MEMORY")  # Store temp tables in memory
        return conn
    
    def get_user(self, user_id: int) -> Optional[Dict]:
        """Get user by ID"""
        conn = self._get_connection()
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        try:
            c.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
            row = c.fetchone()
            return dict(row) if row else None
        finally:
            conn.close()
    
    def create_or_update_user(self, user_id: int, username: str = None, first_name: str = None):
        """Create or update user - optimized with INSERT OR REPLACE"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Use INSERT OR REPLACE for better performance
        c.execute('''INSERT OR REPLACE INTO users 
                     (user_id, username, first_name, last_active_date)
                     VALUES (?, ?, ?, ?)''',
                 (user_id, username, first_name, datetime.now().isoformat()))
        conn.commit()
        conn.close()
    
    def update_user_level(self, user_id: int, level: str, test_completed: bool = True):
        """Update user's CEFR level and mark test as completed"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("UPDATE users SET current_level = ?, level_test_completed = ? WHERE user_id = ?", 
                 (level, 1 if test_completed else 0, user_id))
        conn.commit()
        conn.close()
    
    def has_completed_level_test(self, user_id: int) -> bool:
        """Check if user completed level test - optimized with direct query"""
        conn = self._get_connection()
        c = conn.cursor()
        try:
            c.execute("SELECT level_test_completed FROM users WHERE user_id = ?", (user_id,))
            result = c.fetchone()
            return bool(result[0]) if result and result[0] is not None else False
        finally:
            conn.close()
    
    def update_user_category(self, user_id: int, category: str):
        """Update user's preferred category"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("UPDATE users SET preferred_category = ? WHERE user_id = ?", (category, user_id))
        conn.commit()
        conn.close()
    
    def get_vocabulary(self, level: Optional[str] = None, category: Optional[str] = None) -> List[Dict]:
        """
        Get vocabulary words with optional filters
        Uses caching for better performance when no filters applied
        """
        # Use cache only when no filters (full vocabulary)
        use_cache = level is None and category is None
        
        if use_cache and self._vocabulary_cache is not None:
            cache_age = (datetime.now() - self._vocabulary_cache_time).total_seconds()
            if cache_age < self._cache_ttl:
                # Return cached data
                return self._vocabulary_cache
        
        conn = self._get_connection()
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        
        try:
            query = "SELECT * FROM vocabulary WHERE 1=1"
            params = []
            
            if level:
                query += " AND cefr_level = ?"
                params.append(level)
            
            if category:
                query += " AND category = ?"
                params.append(category)
            
            c.execute(query, params)
            rows = c.fetchall()
            
            words = []
            for row in rows:
                word = dict(row)
                # Parse JSON fields
                word["translations"] = json.loads(word.get("translations", "{}"))
                word["examples"] = json.loads(word.get("examples", "[]"))
                word["synonyms"] = json.loads(word.get("synonyms", "[]"))
                word["antonyms"] = json.loads(word.get("antonyms", "[]"))
                words.append(word)
            
            # Cache full vocabulary if no filters
            if use_cache:
                self._vocabulary_cache = words
                self._vocabulary_cache_time = datetime.now()
            
            return words
        finally:
            conn.close()
    
    def clear_vocabulary_cache(self):
        """Clear vocabulary cache (useful after adding new words)"""
        self._vocabulary_cache = None
        self._vocabulary_cache_time = None
    
    def get_word_by_id(self, word_id: int) -> Optional[Dict]:
        """Get word by ID - optimized with direct SQL query"""
        conn = self._get_connection()
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        try:
            c.execute("SELECT * FROM vocabulary WHERE id = ?", (word_id,))
            row = c.fetchone()
            
            if not row:
                return None
            
            word = dict(row)
            # Parse JSON fields
            word["translations"] = json.loads(word.get("translations", "{}"))
            word["examples"] = json.loads(word.get("examples", "[]"))
            word["synonyms"] = json.loads(word.get("synonyms", "[]"))
            word["antonyms"] = json.loads(word.get("antonyms", "[]"))
            return word
        finally:
            conn.close()
    
    def get_word_by_text(self, word_text: str) -> Optional[Dict]:
        """Get word by text - fast lookup without loading all vocabulary"""
        conn = self._get_connection()
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        try:
            c.execute("SELECT * FROM vocabulary WHERE LOWER(word) = LOWER(?)", (word_text,))
            row = c.fetchone()
            
            if not row:
                return None
            
            word = dict(row)
            # Parse JSON fields
            word["translations"] = json.loads(word.get("translations", "{}"))
            word["examples"] = json.loads(word.get("examples", "[]"))
            word["synonyms"] = json.loads(word.get("synonyms", "[]"))
            word["antonyms"] = json.loads(word.get("antonyms", "[]"))
            return word
        finally:
            conn.close()
    
    def get_user_word_progress(self, user_id: int, word_id: Optional[int] = None) -> List[Dict]:
        """Get user's word progress"""
        conn = self._get_connection()
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        
        try:
            if word_id:
                c.execute('''SELECT * FROM user_word_progress 
                            WHERE user_id = ? AND word_id = ?''', (user_id, word_id))
            else:
                c.execute("SELECT * FROM user_word_progress WHERE user_id = ?", (user_id,))
            
            rows = c.fetchall()
            
            progress_list = []
            for row in rows:
                progress = dict(row)
                progress["quality_history"] = json.loads(progress.get("quality_history", "[]"))
                progress_list.append(progress)
            
            return progress_list
        finally:
            conn.close()
    
    def update_word_progress(self, user_id: int, word_id: int, quality: int):
        """
        Update word progress using SRS algorithm
        
        Args:
            user_id: User ID
            word_id: Word ID
            quality: Quality rating (0-3)
        """
        conn = self._get_connection()
        c = conn.cursor()
        
        try:
            # Get current progress
            c.execute('''SELECT * FROM user_word_progress 
                         WHERE user_id = ? AND word_id = ?''', (user_id, word_id))
            row = c.fetchone()
            
            if row:
                # Update existing progress
                progress = dict(zip([col[0] for col in c.description], row))
                ease_factor = progress.get("ease_factor", 2.5)
                interval_days = progress.get("interval_days", 1)
                repetitions = progress.get("repetitions", 0)
                quality_history = json.loads(progress.get("quality_history", "[]"))
                
                # Calculate new values using SRS
                new_values = SRSAlgorithm.calculate_next_review(
                    ease_factor, interval_days, repetitions, quality
                )
                
                # Update quality history
                quality_history.append({
                    "quality": quality,
                    "date": datetime.now().isoformat()
                })
                
                # Update statistics
                times_reviewed = progress.get("times_reviewed", 0) + 1
                times_correct = progress.get("times_correct", 0)
                times_incorrect = progress.get("times_incorrect", 0)
                
                if quality >= QUALITY_GOOD_VALUE:
                    times_correct += 1
                else:
                    times_incorrect += 1
                
                # Mark as learned if repetitions >= 3 and quality >= GOOD
                is_learned = new_values["repetitions"] >= 3 and quality >= QUALITY_GOOD_VALUE
                
                c.execute('''UPDATE user_word_progress SET
                             ease_factor = ?,
                             interval_days = ?,
                             repetitions = ?,
                             next_review_date = ?,
                             last_review_date = ?,
                             quality_history = ?,
                             times_reviewed = ?,
                             times_correct = ?,
                             times_incorrect = ?,
                             is_learned = ?
                             WHERE user_id = ? AND word_id = ?''',
                         (new_values["ease_factor"],
                          new_values["interval_days"],
                          new_values["repetitions"],
                          new_values["next_review_date"],
                          datetime.now().isoformat(),
                          json.dumps(quality_history),
                          times_reviewed,
                          times_correct,
                          times_incorrect,
                          is_learned,
                          user_id,
                          word_id))
            else:
                # Create new progress entry
                new_values = SRSAlgorithm.calculate_next_review(2.5, 1, 0, quality)
                
                is_learned = False
                times_reviewed = 1
                times_correct = 1 if quality >= QUALITY_GOOD_VALUE else 0
                times_incorrect = 0 if quality >= QUALITY_GOOD_VALUE else 1
                
                c.execute('''INSERT INTO user_word_progress
                             (user_id, word_id, ease_factor, interval_days, repetitions,
                              next_review_date, last_review_date, quality_history,
                              times_reviewed, times_correct, times_incorrect, is_learned)
                             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                         (user_id, word_id,
                          new_values["ease_factor"],
                          new_values["interval_days"],
                          new_values["repetitions"],
                          new_values["next_review_date"],
                          datetime.now().isoformat(),
                          json.dumps([{"quality": quality, "date": datetime.now().isoformat()}]),
                          times_reviewed,
                          times_correct,
                          times_incorrect,
                          is_learned))
            
            # Update user statistics - use the same connection
            c.execute('''SELECT total_reviews, correct_answers, total_answers 
                         FROM users WHERE user_id = ?''', (user_id,))
            user_row = c.fetchone()
            
            if user_row:
                total_reviews = (user_row[0] or 0) + 1
                correct_answers = user_row[1] or 0
                total_answers = (user_row[2] or 0) + 1
                
                if quality >= QUALITY_GOOD_VALUE:
                    correct_answers += 1
                
                c.execute('''UPDATE users SET total_reviews = ?, correct_answers = ?, total_answers = ?
                            WHERE user_id = ?''',
                         (total_reviews, correct_answers, total_answers, user_id))
            
            conn.commit()
        except sqlite3.OperationalError as e:
            logger.error(f"Database error in update_word_progress: {e}")
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def get_words_for_review(self, user_id: int, limit: int = 20) -> List[Dict]:
        """Get words due for review - optimized with batch query"""
        progress_list = self.get_user_word_progress(user_id)
        word_ids = SRSAlgorithm.get_words_for_review(progress_list, limit)
        
        if not word_ids:
            return []
        
        # Batch query instead of N+1 queries
        conn = self._get_connection()
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        
        try:
            placeholders = ','.join('?' * len(word_ids))
            c.execute(f"SELECT * FROM vocabulary WHERE id IN ({placeholders})", word_ids)
            rows = c.fetchall()
            
            words = []
            for row in rows:
                word = dict(row)
                # Parse JSON fields
                word["translations"] = json.loads(word.get("translations", "{}"))
                word["examples"] = json.loads(word.get("examples", "[]"))
                word["synonyms"] = json.loads(word.get("synonyms", "[]"))
                word["antonyms"] = json.loads(word.get("antonyms", "[]"))
                words.append(word)
            
            # Preserve order from word_ids
            word_dict = {w["id"]: w for w in words}
            return [word_dict[wid] for wid in word_ids if wid in word_dict]
        finally:
            conn.close()
    
    def get_learned_words_for_test(self, user_id: int, limit: int = 10) -> List[Dict]:
        """Get learned words for testing - optimized with batch query"""
        progress_list = self.get_user_word_progress(user_id)
        # Get words that are marked as learned (is_learned = True)
        learned_word_ids = [p["word_id"] for p in progress_list if p.get("is_learned", False)]
        
        if not learned_word_ids:
            return []
        
        # Limit the number of words
        if len(learned_word_ids) > limit:
            import random
            learned_word_ids = random.sample(learned_word_ids, limit)
        
        # Batch query instead of N+1 queries
        conn = self._get_connection()
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        
        try:
            placeholders = ','.join('?' * len(learned_word_ids))
            c.execute(f"SELECT * FROM vocabulary WHERE id IN ({placeholders})", learned_word_ids)
            rows = c.fetchall()
            
            words = []
            for row in rows:
                word = dict(row)
                # Parse JSON fields
                word["translations"] = json.loads(word.get("translations", "{}"))
                word["examples"] = json.loads(word.get("examples", "[]"))
                word["synonyms"] = json.loads(word.get("synonyms", "[]"))
                word["antonyms"] = json.loads(word.get("antonyms", "[]"))
                words.append(word)
            
            # Preserve order from learned_word_ids
            word_dict = {w["id"]: w for w in words}
            return [word_dict[wid] for wid in learned_word_ids if wid in word_dict]
        finally:
            conn.close()
    
    def get_daily_new_words_count(self, user_id: int) -> int:
        """
        Get count of new words studied today
        
        ВАЖНО: Эта функция автоматически работает с ежедневным сбросом,
        так как проверяет только сегодняшнюю дату. Каждый день счетчик
        начинается с 0, так как запрос ищет записи только за сегодня.
        """
        conn = self._get_connection()
        c = conn.cursor()
        try:
            today = datetime.now().date().isoformat()
            c.execute('''SELECT new_words_studied FROM daily_stats 
                         WHERE user_id = ? AND date = ?''', (user_id, today))
            result = c.fetchone()
            # Если записи за сегодня нет, возвращаем 0 (новый день = новый счетчик)
            return result[0] if result else 0
        finally:
            conn.close()
    
    def increment_daily_new_words(self, user_id: int, count: int = 1):
        """Increment daily new words count"""
        conn = self._get_connection()
        c = conn.cursor()
        try:
            today = datetime.now().date().isoformat()
            
            # Check if record exists
            c.execute('''SELECT id FROM daily_stats WHERE user_id = ? AND date = ?''',
                     (user_id, today))
            exists = c.fetchone()
            
            if exists:
                c.execute('''UPDATE daily_stats SET new_words_studied = new_words_studied + ?
                            WHERE user_id = ? AND date = ?''', (count, user_id, today))
            else:
                c.execute('''INSERT INTO daily_stats 
                            (user_id, date, new_words_studied, words_studied)
                            VALUES (?, ?, ?, ?)''', (user_id, today, count, count))
            
            conn.commit()
        except sqlite3.OperationalError as e:
            logger.error(f"Database error in increment_daily_new_words: {e}")
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def get_new_words_for_user(self, user_id: int, limit: int = 10, daily_limit: int = 20) -> List[Dict]:
        """
        Get new words for user with daily limit check
        
        Args:
            user_id: User ID
            limit: Maximum words to return
            daily_limit: Maximum new words per day (default 20)
        
        Returns:
            List of new word dictionaries (empty if daily limit reached)
        """
        # Optimize: Get user and daily count in one connection
        conn = self._get_connection()
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        
        try:
            # Get user data
            c.execute("SELECT current_level, preferred_category FROM users WHERE user_id = ?", (user_id,))
            user_row = c.fetchone()
            if not user_row:
                return []
            
            user_level = user_row["current_level"] or "A1"
            category = user_row["preferred_category"]
            
            # Check daily limit
            today = datetime.now().date().isoformat()
            c.execute('''SELECT new_words_studied FROM daily_stats 
                         WHERE user_id = ? AND date = ?''', (user_id, today))
            daily_result = c.fetchone()
            daily_count = daily_result[0] if daily_result else 0
            
            if daily_count >= daily_limit:
                return []  # Daily limit reached
            
            # Get learned word IDs - optimized query
            c.execute("SELECT word_id FROM user_word_progress WHERE user_id = ?", (user_id,))
            learned_word_ids = [row[0] for row in c.fetchall()]
        finally:
            conn.close()
        
        # Calculate how many words we can still study today
        remaining_today = daily_limit - daily_count
        actual_limit = min(limit, remaining_today)
        
        # Get vocabulary filtered by level and category (uses cache if available)
        all_words = self.get_vocabulary(level=user_level, category=category)
        
        # Get new words using SRS algorithm
        new_words = SRSAlgorithm.get_new_words_for_user(
            all_words, learned_word_ids, user_level, category, actual_limit
        )
        
        return new_words
    
    def get_user_statistics(self, user_id: int) -> Dict:
        """Get comprehensive user statistics"""
        user = self.get_user(user_id)
        if not user:
            return {}
        
        progress_list = self.get_user_word_progress(user_id)
        learned_words = [p for p in progress_list if p.get("is_learned", False)]
        
        # Calculate daily stats
        conn = self._get_connection()
        c = conn.cursor()
        try:
            today = datetime.now().date().isoformat()
            c.execute('''SELECT * FROM daily_stats WHERE user_id = ? AND date = ?''',
                     (user_id, today))
            today_stats = c.fetchone()
        finally:
            conn.close()
        
        stats = {
            "user_id": user_id,
            "current_level": user.get("current_level", "A1"),
            "preferred_category": user.get("preferred_category", "general"),
            "streak_days": user.get("streak_days", 0),
            "total_words_learned": len(learned_words),
            "total_reviews": user.get("total_reviews", 0),
            "correct_answers": user.get("correct_answers", 0),
            "total_answers": user.get("total_answers", 0),
            "accuracy": (user.get("correct_answers", 0) / user.get("total_answers", 1)) * 100 if user.get("total_answers", 0) > 0 else 0,
            "today_words_studied": today_stats[3] if today_stats else 0,
            "today_words_reviewed": today_stats[4] if today_stats else 0,
            "today_new_words": today_stats[5] if today_stats and len(today_stats) > 5 else 0,
            "today_correct": today_stats[6] if today_stats and len(today_stats) > 6 else 0,
            "today_total": today_stats[7] if today_stats and len(today_stats) > 7 else 0
        }
        
        return stats

# Quality threshold for correct answers
QUALITY_GOOD_VALUE = QUALITY_GOOD

# XP System Constants
XP_PER_NEW_WORD = 10
XP_PER_REVIEW = 5
XP_PER_CORRECT_ANSWER = 3
XP_PER_ACHIEVEMENT = 50
XP_LEVELS = [0, 100, 300, 600, 1000, 1500, 2200, 3000, 4000, 5000]  # XP required for each level

# Achievement Types
ACHIEVEMENT_TYPES = {
    'first_word': 'Первое слово',
    'words_10': '10 слов',
    'words_50': '50 слов',
    'words_100': '100 слов',
    'words_500': '500 слов',
    'words_1000': '1000 слов',
    'streak_7': 'Серия 7 дней',
    'streak_30': 'Серия 30 дней',
    'streak_100': 'Серия 100 дней',
    'accuracy_90': 'Точность 90%',
    'daily_limit': 'Дневной лимит',
    'level_5': 'Уровень 5',
    'level_10': 'Уровень 10'
}

# Extended DatabaseOperations methods for new features
# These methods are added to the DatabaseOperations class

def add_xp_to_class(self, user_id: int, xp_amount: int, reason: str = "activity"):
    """Add XP to user and check for level up"""
    conn = sqlite3.connect(self.db_path)
    c = conn.cursor()
    
    # Get current XP
    c.execute("SELECT total_xp, current_xp, user_level FROM users WHERE user_id = ?", (user_id,))
    result = c.fetchone()
    
    if not result:
        conn.close()
        return None
    
    total_xp, current_xp, user_level = result
    total_xp = total_xp or 0
    current_xp = current_xp or 0
    user_level = user_level or 1
    
    # Add XP
    new_total_xp = total_xp + xp_amount
    new_current_xp = current_xp + xp_amount
    
    # Check for level up
    new_level = user_level
    for level, required_xp in enumerate(XP_LEVELS, start=1):
        if new_total_xp >= required_xp:
            new_level = level
    
    # Update user
    c.execute('''UPDATE users SET total_xp = ?, current_xp = ?, user_level = ?
                 WHERE user_id = ?''',
             (new_total_xp, new_current_xp, new_level, user_id))
    
    conn.commit()
    conn.close()
    
    level_up = new_level > user_level
    return {
        'level_up': level_up,
        'old_level': user_level,
        'new_level': new_level,
        'total_xp': new_total_xp,
        'current_xp': new_current_xp
    }

# Monkey patch methods to DatabaseOperations class
DatabaseOperations.add_xp = add_xp_to_class

