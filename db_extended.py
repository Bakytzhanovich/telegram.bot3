"""
Extended database operations for new features
This file contains additional methods that extend DatabaseOperations class
"""
import sqlite3
import json
import logging
from datetime import datetime, timedelta
from typing import Optional, List, Dict
from db_operations import DatabaseOperations, XP_PER_NEW_WORD, XP_PER_REVIEW, XP_PER_CORRECT_ANSWER, XP_PER_ACHIEVEMENT, XP_LEVELS, ACHIEVEMENT_TYPES, QUALITY_GOOD_VALUE

logger = logging.getLogger(__name__)

# Extend DatabaseOperations with new methods
def add_xp(self, user_id: int, xp_amount: int, reason: str = "activity"):
    """Add XP to user and check for level up"""
    conn = self._get_connection()
    c = conn.cursor()
    
    try:
        # Get current XP
        c.execute("SELECT total_xp, current_xp, user_level FROM users WHERE user_id = ?", (user_id,))
        result = c.fetchone()
        
        if not result:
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
        
        level_up = new_level > user_level
        return {
            'level_up': level_up,
            'old_level': user_level,
            'new_level': new_level,
            'total_xp': new_total_xp,
            'current_xp': new_current_xp
        }
    except sqlite3.OperationalError as e:
        logger.error(f"Database error in add_xp: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()

def get_user_level_info(self, user_id: int) -> Dict:
    """Get user level information"""
    conn = sqlite3.connect(self.db_path)
    c = conn.cursor()
    c.execute("SELECT total_xp, current_xp, user_level FROM users WHERE user_id = ?", (user_id,))
    result = c.fetchone()
    conn.close()
    
    if not result:
        return {'level': 1, 'total_xp': 0, 'current_xp': 0, 'xp_to_next': XP_LEVELS[0]}
    
    total_xp, current_xp, level = result
    total_xp = total_xp or 0
    current_xp = current_xp or 0
    level = level or 1
    
    # Calculate XP to next level
    if level < len(XP_LEVELS):
        xp_to_next = XP_LEVELS[level] - total_xp
    else:
        xp_to_next = 0
    
    return {
        'level': level,
        'total_xp': total_xp,
        'current_xp': current_xp,
        'xp_to_next': xp_to_next
    }

def unlock_achievement(self, user_id: int, achievement_type: str, achievement_id: str) -> bool:
    """Unlock achievement for user. Returns True if newly unlocked, False if already unlocked"""
    conn = self._get_connection()
    c = conn.cursor()
    
    try:
        # Check if already unlocked
        c.execute('''SELECT id FROM user_achievements 
                     WHERE user_id = ? AND achievement_type = ? AND achievement_id = ?''',
                 (user_id, achievement_type, achievement_id))
        if c.fetchone():
            return False
        
        # Unlock achievement
        c.execute('''INSERT INTO user_achievements (user_id, achievement_type, achievement_id)
                     VALUES (?, ?, ?)''',
                 (user_id, achievement_type, achievement_id))
        
        conn.commit()
    except sqlite3.OperationalError as e:
        logger.error(f"Database error in unlock_achievement: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()
    
    # Add XP for achievement (outside transaction to avoid deadlock)
    try:
        self.add_xp(user_id, XP_PER_ACHIEVEMENT, f"achievement_{achievement_id}")
    except Exception as e:
        logger.error(f"Error adding XP for achievement: {e}")
    
    return True

def get_user_achievements(self, user_id: int) -> List[Dict]:
    """Get all achievements for user"""
    conn = sqlite3.connect(self.db_path)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('''SELECT * FROM user_achievements WHERE user_id = ? ORDER BY unlocked_at DESC''',
             (user_id,))
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def check_achievements(self, user_id: int) -> List[Dict]:
    """Check and unlock achievements based on user progress. Returns list of newly unlocked achievements"""
    stats = self.get_user_statistics(user_id)
    user = self.get_user(user_id)
    level_info = self.get_user_level_info(user_id)
    
    newly_unlocked = []
    
    # Check word count achievements
    word_count = stats.get('total_words_learned', 0)
    achievements_to_check = [
        ('words', 'first_word', 1),
        ('words', 'words_10', 10),
        ('words', 'words_50', 50),
        ('words', 'words_100', 100),
        ('words', 'words_500', 500),
        ('words', 'words_1000', 1000),
    ]
    
    for ach_type, ach_id, threshold in achievements_to_check:
        if word_count >= threshold:
            if self.unlock_achievement(user_id, ach_type, ach_id):
                newly_unlocked.append({'type': ach_type, 'id': ach_id, 'name': ACHIEVEMENT_TYPES.get(ach_id, ach_id)})
    
    # Check streak achievements
    streak = user.get('streak_days', 0) if user else 0
    streak_achievements = [
        ('streak', 'streak_7', 7),
        ('streak', 'streak_30', 30),
        ('streak', 'streak_100', 100),
    ]
    
    for ach_type, ach_id, threshold in streak_achievements:
        if streak >= threshold:
            if self.unlock_achievement(user_id, ach_type, ach_id):
                newly_unlocked.append({'type': ach_type, 'id': ach_id, 'name': ACHIEVEMENT_TYPES.get(ach_id, ach_id)})
    
    # Check accuracy achievements
    accuracy = stats.get('accuracy', 0)
    if accuracy >= 90:
        if self.unlock_achievement(user_id, 'accuracy', 'accuracy_90'):
            newly_unlocked.append({'type': 'accuracy', 'id': 'accuracy_90', 'name': ACHIEVEMENT_TYPES.get('accuracy_90', 'accuracy_90')})
    
    # Check level achievements
    level = level_info.get('level', 1)
    if level >= 5:
        if self.unlock_achievement(user_id, 'level', 'level_5'):
            newly_unlocked.append({'type': 'level', 'id': 'level_5', 'name': ACHIEVEMENT_TYPES.get('level_5', 'level_5')})
    if level >= 10:
        if self.unlock_achievement(user_id, 'level', 'level_10'):
            newly_unlocked.append({'type': 'level', 'id': 'level_10', 'name': ACHIEVEMENT_TYPES.get('level_10', 'level_10')})
    
    return newly_unlocked

# Goals methods
def create_goal(self, user_id: int, goal_type: str, target_value: int, deadline: Optional[str] = None) -> int:
    """Create a new goal for user. Returns goal ID"""
    conn = sqlite3.connect(self.db_path)
    c = conn.cursor()
    c.execute('''INSERT INTO user_goals (user_id, goal_type, target_value, deadline)
                 VALUES (?, ?, ?, ?)''',
             (user_id, goal_type, target_value, deadline))
    goal_id = c.lastrowid
    conn.commit()
    conn.close()
    return goal_id

def update_goal_progress(self, user_id: int, goal_type: str, increment: int = 1):
    """Update progress for active goals of specific type"""
    conn = self._get_connection()
    c = conn.cursor()
    
    try:
        today = datetime.now().date().isoformat()
        c.execute('''UPDATE user_goals 
                     SET current_value = current_value + ?
                     WHERE user_id = ? AND goal_type = ? 
                     AND completed_at IS NULL 
                     AND (deadline IS NULL OR deadline >= ?)''',
                 (increment, user_id, goal_type, today))
        
        conn.commit()
    except sqlite3.OperationalError as e:
        logger.error(f"Database error in update_goal_progress: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()

def get_user_goals(self, user_id: int, include_completed: bool = False) -> List[Dict]:
    """Get user goals"""
    conn = sqlite3.connect(self.db_path)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    if include_completed:
        c.execute('''SELECT * FROM user_goals WHERE user_id = ? ORDER BY created_at DESC''',
                 (user_id,))
    else:
        c.execute('''SELECT * FROM user_goals 
                     WHERE user_id = ? AND completed_at IS NULL 
                     ORDER BY created_at DESC''',
                 (user_id,))
    
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]

# Friends methods
def add_friend_request(self, user_id: int, friend_username: str) -> Optional[Dict]:
    """Add friend request. Returns friend user info if found, None otherwise"""
    conn = sqlite3.connect(self.db_path)
    c = conn.cursor()
    
    # Find friend by username
    c.execute("SELECT user_id FROM users WHERE username = ?", (friend_username,))
    friend_result = c.fetchone()
    
    if not friend_result:
        conn.close()
        return None
    
    friend_id = friend_result[0]
    
    if friend_id == user_id:
        conn.close()
        return None  # Can't add yourself
    
    # Check if already friends or request exists
    c.execute('''SELECT status FROM user_friends 
                 WHERE (user_id = ? AND friend_id = ?) OR (user_id = ? AND friend_id = ?)''',
             (user_id, friend_id, friend_id, user_id))
    existing = c.fetchone()
    
    if existing:
        conn.close()
        return {'status': existing[0]}  # Already friends or request pending
    
    # Create friend request
    c.execute('''INSERT INTO user_friends (user_id, friend_id, status)
                 VALUES (?, ?, 'pending')''',
             (user_id, friend_id))
    
    conn.commit()
    conn.close()
    
    # Get friend info
    friend = self.get_user(friend_id)
    return {'user_id': friend_id, 'username': friend.get('username'), 'first_name': friend.get('first_name')}

def get_user_friends(self, user_id: int, status: str = 'accepted') -> List[Dict]:
    """Get user's friends"""
    conn = sqlite3.connect(self.db_path)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('''SELECT uf.*, u.username, u.first_name, u.total_xp, u.user_level
                 FROM user_friends uf
                 JOIN users u ON uf.friend_id = u.user_id
                 WHERE uf.user_id = ? AND uf.status = ?''',
             (user_id, status))
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]

# Notifications methods
def get_notification_settings(self, user_id: int) -> Dict:
    """Get user notification settings"""
    conn = sqlite3.connect(self.db_path)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM user_notifications WHERE user_id = ?", (user_id,))
    row = c.fetchone()
    conn.close()
    
    if row:
        return dict(row)
    
    # Create default settings
    return self.update_notification_settings(user_id, {
        'reminder_time': '09:00',
        'daily_words_enabled': True,
        'review_reminder_enabled': True,
        'word_of_day_enabled': True,
        'achievement_notifications': True
    })

def update_notification_settings(self, user_id: int, settings: Dict) -> Dict:
    """Update user notification settings"""
    conn = sqlite3.connect(self.db_path)
    c = conn.cursor()
    
    # Use INSERT OR REPLACE
    c.execute('''INSERT OR REPLACE INTO user_notifications 
                 (user_id, reminder_time, daily_words_enabled, review_reminder_enabled, 
                  word_of_day_enabled, achievement_notifications)
                 VALUES (?, ?, ?, ?, ?, ?)''',
             (user_id,
              settings.get('reminder_time', '09:00'),
              1 if settings.get('daily_words_enabled', True) else 0,
              1 if settings.get('review_reminder_enabled', True) else 0,
              1 if settings.get('word_of_day_enabled', True) else 0,
              1 if settings.get('achievement_notifications', True) else 0))
    
    conn.commit()
    conn.close()
    
    return self.get_notification_settings(user_id)

# Leaderboard methods
def get_leaderboard(self, leaderboard_type: str = 'weekly', limit: int = 10) -> List[Dict]:
    """Get leaderboard. Types: weekly, all_time, friends"""
    conn = sqlite3.connect(self.db_path)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    if leaderboard_type == 'all_time':
        c.execute('''SELECT u.user_id, u.username, u.first_name, u.total_xp, u.user_level,
                     u.total_words_learned, u.streak_days
                     FROM users u
                     WHERE u.total_xp > 0
                     ORDER BY u.total_xp DESC
                     LIMIT ?''', (limit,))
    elif leaderboard_type == 'weekly':
        # Get current week start (Monday)
        today = datetime.now().date()
        week_start = (today - timedelta(days=today.weekday())).isoformat()
        
        c.execute('''SELECT u.user_id, u.username, u.first_name, wl.words_studied, wl.xp_earned
                     FROM weekly_leaderboard wl
                     JOIN users u ON wl.user_id = u.user_id
                     WHERE wl.week_start_date = ?
                     ORDER BY wl.xp_earned DESC, wl.words_studied DESC
                     LIMIT ?''', (week_start, limit))
    else:
        conn.close()
        return []
    
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]

# Attach all methods to DatabaseOperations class
DatabaseOperations.add_xp = add_xp
DatabaseOperations.get_user_level_info = get_user_level_info
DatabaseOperations.unlock_achievement = unlock_achievement
DatabaseOperations.get_user_achievements = get_user_achievements
DatabaseOperations.check_achievements = check_achievements
DatabaseOperations.create_goal = create_goal
DatabaseOperations.update_goal_progress = update_goal_progress
DatabaseOperations.get_user_goals = get_user_goals
def get_friend_requests(self, user_id: int) -> List[Dict]:
    """Get pending friend requests for user"""
    conn = sqlite3.connect(self.db_path)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('''SELECT uf.*, u.username, u.first_name
                 FROM user_friends uf
                 JOIN users u ON uf.user_id = u.user_id
                 WHERE uf.friend_id = ? AND uf.status = 'pending' ''',
             (user_id,))
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def accept_friend_request(self, user_id: int, friend_id: int):
    """Accept friend request"""
    conn = sqlite3.connect(self.db_path)
    c = conn.cursor()
    
    # Update request to accepted
    c.execute('''UPDATE user_friends SET status = 'accepted'
                 WHERE user_id = ? AND friend_id = ? AND status = 'pending' ''',
             (friend_id, user_id))
    
    # Create reverse relationship
    c.execute('''INSERT OR IGNORE INTO user_friends (user_id, friend_id, status)
                 VALUES (?, ?, 'accepted')''',
             (user_id, friend_id))
    
    conn.commit()
    conn.close()

DatabaseOperations.add_friend_request = add_friend_request
DatabaseOperations.get_user_friends = get_user_friends
DatabaseOperations.get_friend_requests = get_friend_requests
DatabaseOperations.accept_friend_request = accept_friend_request
def get_users_for_reminder(self, reminder_type: str, current_time: str) -> List[int]:
    """Get list of user IDs who should receive reminder"""
    conn = sqlite3.connect(self.db_path)
    c = conn.cursor()
    
    if reminder_type == 'daily_words':
        c.execute('''SELECT user_id FROM user_notifications 
                     WHERE daily_words_enabled = 1 AND reminder_time = ?''',
                 (current_time,))
    elif reminder_type == 'review':
        c.execute('''SELECT user_id FROM user_notifications 
                     WHERE review_reminder_enabled = 1 AND reminder_time = ?''',
                 (current_time,))
    elif reminder_type == 'word_of_day':
        c.execute('''SELECT user_id FROM user_notifications 
                     WHERE word_of_day_enabled = 1 AND reminder_time = ?''',
                 (current_time,))
    else:
        conn.close()
        return []
    
    user_ids = [row[0] for row in c.fetchall()]
    conn.close()
    return user_ids

# Recommendations System
def get_recommendations(self, user_id: int, limit: int = 5) -> Dict:
    """Get personalized recommendations for user"""
    stats = self.get_user_statistics(user_id)
    user = self.get_user(user_id)
    
    if not user:
        return {'words': [], 'categories': [], 'weak_areas': []}
    
    user_level = user.get('current_level', 'A1')
    category = user.get('preferred_category', 'general')
    
    # Get words user hasn't learned yet
    learned_word_ids = [p['word_id'] for p in self.get_user_word_progress(user_id) if p.get('is_learned')]
    
    # Recommend words from user's level
    all_words = self.get_vocabulary(level=user_level, category=category)
    recommended_words = [w for w in all_words if w['id'] not in learned_word_ids][:limit]
    
    # Recommend categories based on progress
    categories = ['general', 'business', 'it', 'travel', 'academic', 'medical', 'legal']
    category_progress = {}
    for cat in categories:
        cat_words = self.get_vocabulary(level=user_level, category=cat)
        learned_cat_words = sum(1 for w in cat_words if w['id'] in learned_word_ids)
        total_cat_words = len(cat_words)
        if total_cat_words > 0:
            category_progress[cat] = learned_cat_words / total_cat_words
    
    # Recommend category with lowest progress
    recommended_categories = sorted(category_progress.items(), key=lambda x: x[1])[:3]
    
    # Identify weak areas (words with low accuracy)
    weak_words = []
    progress_list = self.get_user_word_progress(user_id)
    for progress in progress_list:
        if progress.get('times_reviewed', 0) > 0:
            accuracy = progress.get('times_correct', 0) / progress.get('times_reviewed', 1) * 100
            if accuracy < 50:  # Less than 50% accuracy
                word = self.get_word_by_id(progress['word_id'])
                if word:
                    weak_words.append({'word': word, 'accuracy': accuracy})
    
    weak_words.sort(key=lambda x: x['accuracy'])
    
    return {
        'words': recommended_words,
        'categories': [cat for cat, _ in recommended_categories],
        'weak_areas': weak_words[:limit]
    }

# Analytics System
def get_study_history(self, user_id: int, days: int = 30) -> List[Dict]:
    """Get study history for user"""
    conn = sqlite3.connect(self.db_path)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    start_date = (datetime.now() - timedelta(days=days)).date().isoformat()
    
    c.execute('''SELECT date, words_studied, words_reviewed, new_words_studied, 
                 correct_answers, total_answers, study_time_minutes
                 FROM daily_stats
                 WHERE user_id = ? AND date >= ?
                 ORDER BY date DESC''',
             (user_id, start_date))
    
    rows = c.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def get_weak_words(self, user_id: int, limit: int = 10) -> List[Dict]:
    """Get words with lowest accuracy"""
    progress_list = self.get_user_word_progress(user_id)
    weak_words = []
    
    for progress in progress_list:
        if progress.get('times_reviewed', 0) > 0:
            accuracy = progress.get('times_correct', 0) / progress.get('times_reviewed', 1) * 100
            word = self.get_word_by_id(progress['word_id'])
            if word:
                weak_words.append({
                    'word': word,
                    'accuracy': accuracy,
                    'times_reviewed': progress.get('times_reviewed', 0),
                    'times_correct': progress.get('times_correct', 0)
                })
    
    weak_words.sort(key=lambda x: x['accuracy'])
    return weak_words[:limit]

def get_strength_words(self, user_id: int, limit: int = 10) -> List[Dict]:
    """Get words with highest accuracy"""
    progress_list = self.get_user_word_progress(user_id)
    strong_words = []
    
    for progress in progress_list:
        if progress.get('times_reviewed', 0) >= 3:  # At least 3 reviews
            accuracy = progress.get('times_correct', 0) / progress.get('times_reviewed', 1) * 100
            if accuracy >= 80:  # High accuracy
                word = self.get_word_by_id(progress['word_id'])
                if word:
                    strong_words.append({
                        'word': word,
                        'accuracy': accuracy,
                        'times_reviewed': progress.get('times_reviewed', 0)
                    })
    
    strong_words.sort(key=lambda x: x['accuracy'], reverse=True)
    return strong_words[:limit]

DatabaseOperations.get_notification_settings = get_notification_settings
DatabaseOperations.update_notification_settings = update_notification_settings
DatabaseOperations.get_users_for_reminder = get_users_for_reminder
DatabaseOperations.get_leaderboard = get_leaderboard
def get_phrases(self, level: Optional[str] = None, category: Optional[str] = None, limit: int = 10) -> List[Dict]:
    """Get phrases"""
    conn = sqlite3.connect(self.db_path)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    query = "SELECT * FROM phrases WHERE 1=1"
    params = []
    
    if level:
        query += " AND cefr_level = ?"
        params.append(level)
    
    if category:
        query += " AND category = ?"
        params.append(category)
    
    query += " ORDER BY RANDOM() LIMIT ?"
    params.append(limit)
    
    c.execute(query, params)
    rows = c.fetchall()
    conn.close()
    
    phrases = []
    for row in rows:
        phrase = dict(row)
        if phrase.get('examples'):
            try:
                phrase['examples'] = json.loads(phrase['examples'])
            except:
                phrase['examples'] = []
        phrases.append(phrase)
    
    return phrases

def get_idioms(self, level: Optional[str] = None, category: Optional[str] = None, limit: int = 10) -> List[Dict]:
    """Get idioms"""
    conn = sqlite3.connect(self.db_path)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    query = "SELECT * FROM idioms WHERE 1=1"
    params = []
    
    if level:
        query += " AND cefr_level = ?"
        params.append(level)
    
    if category:
        query += " AND category = ?"
        params.append(category)
    
    query += " ORDER BY RANDOM() LIMIT ?"
    params.append(limit)
    
    c.execute(query, params)
    rows = c.fetchall()
    conn.close()
    
    idioms = []
    for row in rows:
        idiom = dict(row)
        if idiom.get('examples'):
            try:
                idiom['examples'] = json.loads(idiom['examples'])
            except:
                idiom['examples'] = []
        idioms.append(idiom)
    
    return idioms

DatabaseOperations.get_recommendations = get_recommendations
DatabaseOperations.get_study_history = get_study_history
DatabaseOperations.get_weak_words = get_weak_words
DatabaseOperations.get_strength_words = get_strength_words
DatabaseOperations.get_phrases = get_phrases
DatabaseOperations.get_idioms = get_idioms

# Chat history methods
def save_chat_message(self, user_id: int, message: str, response: str, 
                     cefr_level: str, topic: str, errors_detected: Optional[str] = None,
                     corrections: Optional[str] = None) -> bool:
    """Save chat message to history"""
    conn = self._get_connection()
    c = conn.cursor()
    
    try:
        c.execute('''INSERT INTO chat_history 
                     (user_id, message, response, cefr_level, topic, errors_detected, corrections)
                     VALUES (?, ?, ?, ?, ?, ?, ?)''',
                 (user_id, message, response, cefr_level, topic, errors_detected, corrections))
        conn.commit()
        return True
    except Exception as e:
        logger.error(f"Error saving chat message: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def get_chat_history(self, user_id: int, limit: int = 10) -> List[Dict]:
    """Get chat history for user"""
    conn = self._get_connection()
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    try:
        c.execute('''SELECT message, response, cefr_level, topic, errors_detected, corrections, created_at
                     FROM chat_history
                     WHERE user_id = ?
                     ORDER BY created_at DESC
                     LIMIT ?''',
                 (user_id, limit))
        rows = c.fetchall()
        
        history = []
        for row in rows:
            msg = dict(row)
            if msg.get('errors_detected'):
                try:
                    msg['errors_detected'] = json.loads(msg['errors_detected'])
                except:
                    msg['errors_detected'] = None
            history.append(msg)
        
        # Возвращаем в обратном порядке (старые сначала)
        return list(reversed(history))
    except Exception as e:
        logger.error(f"Error getting chat history: {e}")
        return []
    finally:
        conn.close()

def get_chat_statistics(self, user_id: int) -> Dict:
    """Get chat statistics for user"""
    conn = sqlite3.connect(self.db_path)
    c = conn.cursor()
    
    try:
        # Total messages
        c.execute("SELECT COUNT(*) FROM chat_history WHERE user_id = ?", (user_id,))
        total_messages = c.fetchone()[0] or 0
        
        # Messages by level
        c.execute('''SELECT cefr_level, COUNT(*) as count
                     FROM chat_history
                     WHERE user_id = ?
                     GROUP BY cefr_level''',
                 (user_id,))
        by_level = {row[0]: row[1] for row in c.fetchall()}
        
        # Messages by topic
        c.execute('''SELECT topic, COUNT(*) as count
                     FROM chat_history
                     WHERE user_id = ? AND topic IS NOT NULL
                     GROUP BY topic''',
                 (user_id,))
        by_topic = {row[0]: row[1] for row in c.fetchall()}
        
        # Total errors detected
        c.execute('''SELECT COUNT(*) FROM chat_history
                     WHERE user_id = ? AND errors_detected IS NOT NULL''',
                 (user_id,))
        total_errors = c.fetchone()[0] or 0
        
        conn.close()
        
        return {
            'total_messages': total_messages,
            'by_level': by_level,
            'by_topic': by_topic,
            'total_errors': total_errors,
            'error_rate': (total_errors / total_messages * 100) if total_messages > 0 else 0
        }
    except Exception as e:
        logger.error(f"Error getting chat statistics: {e}")
        conn.close()
        return {
            'total_messages': 0,
            'by_level': {},
            'by_topic': {},
            'total_errors': 0,
            'error_rate': 0
        }

DatabaseOperations.save_chat_message = save_chat_message
DatabaseOperations.get_chat_history = get_chat_history
DatabaseOperations.get_chat_statistics = get_chat_statistics

