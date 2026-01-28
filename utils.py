"""
Вспомогательные функции для форматирования и утилиты
"""
import json
import random
from typing import List, Dict, Optional


def create_progress_bar(current: int, total: int, length: int = 20, filled_char: str = "█", empty_char: str = "░") -> str:
    """
    Создает визуальный прогресс-бар
    
    Args:
        current: Текущее значение
        total: Максимальное значение
        length: Длина прогресс-бара в символах
        filled_char: Символ для заполненной части
        empty_char: Символ для пустой части
    
    Returns:
        Строка с прогресс-баром
    """
    if total == 0:
        return empty_char * length
    
    percentage = (current / total) * 100
    filled = int((current / total) * length)
    empty = length - filled
    
    bar = filled_char * filled + empty_char * empty
    return f"{bar} {percentage:.0f}%"


def format_word_card(word: Dict, daily_count: int = 0, daily_limit: int = 20, show_progress: bool = True) -> str:
    """
    Форматирует карточку слова с информацией о прогрессе
    
    Args:
        word: Словарь с данными слова
        daily_count: Количество изученных слов сегодня
        daily_limit: Лимит слов в день
        show_progress: Показывать ли прогресс
    
    Returns:
        Отформатированная карточка слова
    """
    # Прогресс-бар
    progress_info = ""
    if show_progress and daily_limit > 0:
        progress_bar = create_progress_bar(daily_count, daily_limit)
        progress_info = f"📊 *Прогресс сегодня:* {progress_bar}\n{daily_count}/{daily_limit} слов\n\n"
    
    # Основная информация о слове
    card = f"""
📚 *Новое слово*

{progress_info}━━━━━━━━━━━━━━━━━━━━
📖 *{word.get('word', '')}*
🔊 {word.get('transcription', '') or '—'}
━━━━━━━━━━━━━━━━━━━━
"""
    
    # Перевод
    translations = word.get('translations', {})
    if isinstance(translations, str):
        translations = json.loads(translations)
    
    if translations.get('ru'):
        card += f"\n🇷🇺 *Перевод:* {translations['ru']}\n"
    
    # Часть речи
    if word.get('part_of_speech'):
        card += f"📝 *Часть речи:* {word.get('part_of_speech')}\n"
    
    # Примеры
    examples = word.get('examples', [])
    if examples:
        if isinstance(examples, str):
            examples = json.loads(examples)
        if examples and len(examples) > 0:
            card += "\n💬 *Примеры:*\n"
            for i, example in enumerate(examples[:2], 1):  # Показываем максимум 2 примера
                en_example = example.get('en', '')
                ru_example = example.get('ru', '')
                if en_example:
                    card += f"{i}. {en_example}\n"
                    if ru_example:
                        card += f"   {ru_example}\n"
    
    # Синонимы
    synonyms = word.get('synonyms', [])
    if synonyms:
        if isinstance(synonyms, str):
            synonyms = json.loads(synonyms)
        if synonyms:
            card += f"\n🔗 *Синонимы:* {', '.join(synonyms[:3])}\n"
    
    # Уровень и категория
    if word.get('level'):
        card += f"\n📊 *Уровень:* {word.get('level')}"
    if word.get('category'):
        card += f" | *Категория:* {word.get('category')}"
    
    return card


def format_review_word_card(word: Dict, next_review_days: Optional[int] = None) -> str:
    """
    Форматирует карточку слова для повторения
    
    Args:
        word: Словарь с данными слова
        next_review_days: Через сколько дней следующее повторение
    
    Returns:
        Отформатированная карточка слова
    """
    card = f"""
🔄 *Повторение слова*

━━━━━━━━━━━━━━━━━━━━
📖 *{word.get('word', '')}*
🔊 {word.get('transcription', '') or '—'}
━━━━━━━━━━━━━━━━━━━━
"""
    
    translations = word.get('translations', {})
    if isinstance(translations, str):
        translations = json.loads(translations)
    
    if translations.get('ru'):
        card += f"\n🇷🇺 *Перевод:* {translations['ru']}\n"
    
    if next_review_days is not None:
        if next_review_days == 0:
            card += "\n⏰ *Следующее повторение:* сегодня\n"
        elif next_review_days == 1:
            card += "\n⏰ *Следующее повторение:* завтра\n"
        else:
            card += f"\n⏰ *Следующее повторение:* через {next_review_days} дней\n"
    
    return card


def escape_markdown(text: str) -> str:
    """
    Экранирует специальные символы Markdown
    
    Args:
        text: Текст для экранирования
    
    Returns:
        Экранированный текст
    """
    if not text:
        return ""
    
    # Символы, которые нужно экранировать в Markdown
    special_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
    
    result = str(text)
    for char in special_chars:
        result = result.replace(char, f'\\{char}')
    
    return result


def get_achievement_message(word_count: int, streak: int = 0, daily_limit_reached: bool = False) -> Optional[str]:
    """
    Возвращает сообщение о достижении, если есть
    
    Args:
        word_count: Количество изученных слов
        streak: Серия дней
        daily_limit_reached: Достигнут ли дневной лимит
    
    Returns:
        Сообщение о достижении или None
    """
    from messages import BotMessages
    
    if daily_limit_reached:
        return BotMessages.ACHIEVEMENT_DAILY_LIMIT
    
    if word_count == 1:
        return BotMessages.ACHIEVEMENT_FIRST_WORD
    elif word_count == 10:
        return BotMessages.ACHIEVEMENT_10_WORDS
    elif word_count == 50:
        return BotMessages.ACHIEVEMENT_50_WORDS
    elif word_count == 100:
        return BotMessages.ACHIEVEMENT_100_WORDS
    
    if streak == 7:
        return BotMessages.ACHIEVEMENT_STREAK_7
    elif streak == 30:
        return BotMessages.ACHIEVEMENT_STREAK_30
    
    return None


def parse_json_field(field) -> Dict:
    """
    Парсит JSON поле (может быть строкой или словарем)
    
    Args:
        field: Поле для парсинга
    
    Returns:
        Распарсенный словарь
    """
    if isinstance(field, dict):
        return field
    elif isinstance(field, str):
        try:
            return json.loads(field)
        except (json.JSONDecodeError, TypeError):
            return {}
    return {}


def format_level_test_results(calculated_level: str, level_name: str, scores_by_level: Dict, 
                             total_correct: int, total_questions: int, percentage: float) -> str:
    """
    Форматирует результаты теста уровня
    
    Args:
        calculated_level: Определенный уровень (A1-C2)
        level_name: Название уровня
        scores_by_level: Словарь с результатами по уровням
        total_correct: Всего правильных ответов
        total_questions: Всего вопросов
        percentage: Процент правильных ответов
    
    Returns:
        Отформатированное сообщение с результатами
    """
    results_text = f"""
📈 *Тест уровня завершен!*

━━━━━━━━━━━━━━━━━━━━
🎯 *Ваш уровень:* {calculated_level} ({level_name})
━━━━━━━━━━━━━━━━━━━━

📊 *Общие результаты:*
• Правильных ответов: {total_correct}/{total_questions}
• Точность: {percentage:.1f}%

━━━━━━━━━━━━━━━━━━━━
📋 *Результаты по уровням:*
"""
    
    for level in ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']:
        if level in scores_by_level and scores_by_level[level][1] > 0:
            correct, total = scores_by_level[level]
            percentage_level = (correct / total * 100) if total > 0 else 0
            bar = create_progress_bar(correct, total, length=10)
            results_text += f"• {level}: {bar} ({correct}/{total})\n"
    
    results_text += f"\n━━━━━━━━━━━━━━━━━━━━\n"
    results_text += f"✅ Ваш уровень установлен на {calculated_level}.\n"
    results_text += f"Теперь вы можете начать изучать слова!"
    
    return results_text





