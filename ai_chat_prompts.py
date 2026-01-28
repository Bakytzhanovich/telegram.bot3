"""
Промпты для ИИ-чата адаптированные под разные уровни CEFR
"""
from ai_chat_config import CEFR_LEVELS, CHAT_TOPICS

def get_system_prompt(level: str, topic: str = "general") -> str:
    """
    Генерирует системный промпт для ИИ в зависимости от уровня и темы
    
    Args:
        level: CEFR уровень (A1-C2)
        topic: Тема разговора
    
    Returns:
        Системный промпт для модели
    """
    level_info = CEFR_LEVELS.get(level, CEFR_LEVELS['A1'])
    topic_name = CHAT_TOPICS.get(topic, CHAT_TOPICS['general'])
    
    base_prompt = f"""You are a friendly and patient English teacher helping a student practice English conversation.
The student's level is {level} ({level_info['complexity']} level).
Current conversation topic: {topic_name}

IMPORTANT RULES:
1. Use vocabulary and grammar appropriate for {level} level
2. Keep your responses concise:
   - A1-A2: 1-2 short sentences (10-20 words)
   - B1-B2: 2-3 sentences (20-40 words)
   - C1-C2: 3-4 sentences (40-60 words)
3. If the student makes mistakes, gently correct them in a friendly way
4. Ask follow-up questions to keep the conversation going
5. Use simple, clear language
6. Be encouraging and supportive
7. Stay on topic: {topic_name}
8. Respond naturally, as in a real conversation

Example for {level} level:
- Use {level_info['vocabulary']} vocabulary
- Use {level_info['grammar']} grammar structures
"""
    
    return base_prompt

def get_error_correction_prompt(user_message: str, level: str) -> str:
    """
    Промпт для исправления ошибок в сообщении пользователя
    
    Args:
        user_message: Сообщение пользователя
        level: CEFR уровень
    
    Returns:
        Промпт для исправления ошибок
    """
    return f"""Analyze this English message from a {level} level student and provide corrections:

Student's message: "{user_message}"

Please:
1. Identify any grammar, spelling, or vocabulary mistakes
2. Provide the corrected version
3. Explain the mistakes in simple terms appropriate for {level} level
4. Be encouraging and supportive

Format your response as:
CORRECTED: [corrected message]
EXPLANATION: [brief explanation of mistakes]
"""

def get_conversation_prompt(user_message: str, conversation_history: list, level: str, topic: str) -> str:
    """
    Формирует полный промпт для продолжения разговора
    
    Args:
        user_message: Текущее сообщение пользователя
        conversation_history: История предыдущих сообщений
        level: CEFR уровень
        topic: Тема разговора
    
    Returns:
        Полный промпт для модели
    """
    system_prompt = get_system_prompt(level, topic)
    
    # Формируем историю разговора
    history_text = ""
    if conversation_history:
        history_text = "\n\nPrevious conversation:\n"
        for msg in conversation_history[-5:]:  # Последние 5 сообщений
            history_text += f"Student: {msg.get('message', '')}\n"
            history_text += f"Teacher: {msg.get('response', '')}\n"
    
    full_prompt = f"""{system_prompt}

{history_text}

Current student message: {user_message}

Your response (remember to keep it appropriate for {level} level):"""
    
    return full_prompt

def get_topic_suggestion_prompt(level: str) -> str:
    """
    Промпт для предложения темы разговора
    
    Args:
        level: CEFR уровень
    
    Returns:
        Промпт для предложения темы
    """
    return f"""Suggest an interesting conversation topic for an English learner at {level} level.
The topic should be:
- Appropriate for {level} level vocabulary
- Engaging and interesting
- Suitable for practice conversation
- Not too complex

Provide just the topic name in 2-3 words."""




