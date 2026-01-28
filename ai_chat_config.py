"""
Конфигурация для ИИ-чата с Ollama
Настройки подключения и параметры генерации
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Настройки Ollama
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")  # Используем загруженную модель
OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "30"))

# Параметры генерации
GENERATION_TEMPERATURE = float(os.getenv("GENERATION_TEMPERATURE", "0.7"))
GENERATION_MAX_TOKENS = int(os.getenv("GENERATION_MAX_TOKENS", "200"))
GENERATION_TOP_P = float(os.getenv("GENERATION_TOP_P", "0.9"))

# Настройки контекста
MAX_HISTORY_MESSAGES = int(os.getenv("MAX_HISTORY_MESSAGES", "10"))  # Количество сообщений в контексте
MAX_MESSAGE_LENGTH = int(os.getenv("MAX_MESSAGE_LENGTH", "500"))  # Максимальная длина сообщения пользователя

# Настройки исправления ошибок
ENABLE_ERROR_CORRECTION = os.getenv("ENABLE_ERROR_CORRECTION", "true").lower() == "true"
ERROR_CORRECTION_MODEL = os.getenv("ERROR_CORRECTION_MODEL", OLLAMA_MODEL)

# Уровни CEFR для адаптации
CEFR_LEVELS = {
    'A1': {'complexity': 'very_simple', 'vocabulary': 'basic', 'grammar': 'present_simple'},
    'A2': {'complexity': 'simple', 'vocabulary': 'elementary', 'grammar': 'basic_tenses'},
    'B1': {'complexity': 'intermediate', 'vocabulary': 'intermediate', 'grammar': 'all_tenses'},
    'B2': {'complexity': 'upper_intermediate', 'vocabulary': 'advanced', 'grammar': 'complex'},
    'C1': {'complexity': 'advanced', 'vocabulary': 'sophisticated', 'grammar': 'native_like'},
    'C2': {'complexity': 'proficient', 'vocabulary': 'native', 'grammar': 'native'}
}

# Темы для чата
CHAT_TOPICS = {
    'general': 'Общие темы',
    'daily_life': 'Повседневная жизнь',
    'travel': 'Путешествия',
    'business': 'Бизнес',
    'technology': 'Технологии',
    'culture': 'Культура',
    'food': 'Еда',
    'sports': 'Спорт',
    'education': 'Образование',
    'health': 'Здоровье'
}


