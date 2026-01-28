"""
Spaced Repetition System (SRS) implementation
Based on SM-2 algorithm (similar to Anki)
"""
from datetime import datetime, timedelta
from typing import Dict, Optional
import json

# Quality ratings for SRS
QUALITY_AGAIN = 0  # Complete blackout
QUALITY_HARD = 1   # Incorrect response, but remembered
QUALITY_GOOD = 2   # Correct response with effort
QUALITY_EASY = 3   # Perfect response, too easy

class SRSAlgorithm:
    """
    Implements SM-2 algorithm for spaced repetition
    """
    
    @staticmethod
    def calculate_next_review(
        ease_factor: float,
        interval_days: int,
        repetitions: int,
        quality: int
    ) -> Dict:
        """
        Calculate next review date and update ease factor based on quality
        
        Args:
            ease_factor: Current ease factor (default 2.5)
            interval_days: Current interval in days
            repetitions: Number of successful repetitions
            quality: Quality of response (0-3)
        
        Returns:
            Dict with updated values: ease_factor, interval_days, repetitions, next_review_date
        """
        # Update ease factor based on quality
        # EF' = EF + (0.1 - (5 - q) * (0.08 + (5 - q) * 0.02))
        ease_factor = max(1.3, ease_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)))
        
        if quality < QUALITY_GOOD:  # Again or Hard
            # Reset repetitions and interval
            repetitions = 0
            interval_days = 1
        else:
            # Increase repetitions
            repetitions += 1
            
            if repetitions == 1:
                interval_days = 1
            elif repetitions == 2:
                interval_days = 6
            else:
                interval_days = int(interval_days * ease_factor)
        
        # Calculate next review date
        next_review_date = datetime.now() + timedelta(days=interval_days)
        
        return {
            "ease_factor": round(ease_factor, 2),
            "interval_days": interval_days,
            "repetitions": repetitions,
            "next_review_date": next_review_date.isoformat()
        }
    
    @staticmethod
    def get_words_for_review(user_word_progress_list: list, limit: int = 20) -> list:
        """
        Get words that are due for review
        
        Args:
            user_word_progress_list: List of user_word_progress records
            limit: Maximum number of words to return
        
        Returns:
            List of word IDs due for review
        """
        now = datetime.now()
        due_words = []
        
        for progress in user_word_progress_list:
            if not progress.get("is_learned", False):
                # New words (never reviewed) are always due
                if not progress.get("next_review_date"):
                    due_words.append(progress["word_id"])
                else:
                    # Check if review is due
                    next_review = datetime.fromisoformat(progress["next_review_date"])
                    if next_review <= now:
                        due_words.append(progress["word_id"])
            
            if len(due_words) >= limit:
                break
        
        return due_words
    
    @staticmethod
    def get_new_words_for_user(
        all_words: list,
        learned_word_ids: list,
        user_level: str,
        category: Optional[str] = None,
        limit: int = 10
    ) -> list:
        """
        Get new words for user based on their level and category
        Returns ONLY words at user's exact level (not below)
        
        Args:
            all_words: List of all vocabulary words
            learned_word_ids: List of word IDs user has already learned
            user_level: User's CEFR level
            category: Optional category filter
            limit: Maximum number of words to return
        
        Returns:
            List of new word dictionaries at user's exact level
        """
        # Filter words by EXACT level and category
        suitable_words = []
        for word in all_words:
            word_level = word.get("cefr_level", "A1")
            
            # Include ONLY words at user's exact level
            if word_level == user_level:
                if category is None or word.get("category") == category:
                    if word["id"] not in learned_word_ids:
                        suitable_words.append(word)
        
        # Return limited number of words
        return suitable_words[:limit]

