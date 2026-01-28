# 📋 План интеграции ИИ-чата для практики английского

## 🎯 Обзор проекта

ИИ-чат интегрирован в Telegram-бота для практики английского языка. Система использует Ollama с моделью `llama3.2:3b` для генерации ответов, адаптированных под уровень CEFR пользователя.

---

## 🏗️ Архитектура системы

### Компоненты системы

```
┌─────────────────────────────────────────────────────────────┐
│                    Telegram Bot (aiogram)                    │
│  ┌──────────────────────────────────────────────────────┐   │
│  │         telegram_bot_v2.py (Handlers)                │   │
│  │  • ai_chat_callback()                                 │   │
│  │  • start_chat_callback()                             │   │
│  │  • chat_message_handler()                            │   │
│  │  • select_chat_topic_callback()                      │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              AI Chat Module (ai_chat.py)                    │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  OllamaClient                                         │  │
│  │  • check_connection()                                 │  │
│  │  • generate_response()                                │  │
│  │  • stream_response()                                  │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  ErrorCorrector                                       │  │
│  │  • detect_and_correct()                               │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  ChatManager                                           │  │
│  │  • get_conversation_history()                          │  │
│  │  • generate_chat_response()                           │  │
│  │  • save_message()                                      │  │
│  │  • suggest_topic()                                    │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              Prompts & Config (ai_chat_prompts.py)           │
│  • get_system_prompt()                                       │
│  • get_error_correction_prompt()                             │
│  • get_conversation_prompt()                                 │
│  • get_topic_suggestion_prompt()                             │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    Ollama Server                              │
│  • Model: llama3.2:3b                                        │
│  • API: http://localhost:11434                               │
│  • Endpoint: /api/generate                                   │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              Database (SQLite)                                │
│  • chat_history table                                        │
│  • Сохранение сообщений и исправлений                        │
└─────────────────────────────────────────────────────────────┘
```

---

## 📦 Структура файлов

### Основные модули

1. **`ai_chat.py`** - Основной модуль ИИ-чата
   - `OllamaClient` - Клиент для работы с Ollama API
   - `ErrorCorrector` - Обнаружение и исправление ошибок
   - `ChatManager` - Управление чатом и контекстом

2. **`ai_chat_config.py`** - Конфигурация
   - Настройки Ollama (URL, модель, таймауты)
   - Параметры генерации (temperature, max_tokens, top_p)
   - Уровни CEFR и темы разговора

3. **`ai_chat_prompts.py`** - Промпты для ИИ
   - Системные промпты для разных уровней
   - Промпты для исправления ошибок
   - Промпты для генерации ответов

4. **`telegram_bot_v2.py`** - Интеграция в бота
   - Обработчики callback-запросов
   - FSM состояния для чата
   - UI элементы (клавиатуры)

---

## 🔄 Поток данных

### 1. Инициализация

```python
# При запуске бота
ollama_client = OllamaClient()
if ollama_client.check_connection():
    chat_manager = ChatManager(ollama_client, db)
    logger.info("AI Chat initialized successfully")
else:
    chat_manager = None
    logger.warning("Ollama not available")
```

### 2. Пользователь открывает ИИ-чат

```
Пользователь → Главное меню → "🤖 ИИ Чат"
    ↓
ai_chat_callback()
    ↓
Проверка: прошел ли тест уровня?
    ↓
Проверка: доступен ли chat_manager?
    ↓
Отображение меню чата
```

### 3. Начало разговора

```
Пользователь → "💬 Начать чат"
    ↓
start_chat_callback()
    ↓
Установка FSM состояния: ChatStates.chatting
    ↓
Сохранение уровня и темы в state
    ↓
Приветственное сообщение
```

### 4. Обработка сообщения пользователя

```
Пользователь отправляет сообщение
    ↓
chat_message_handler()
    ↓
Получение уровня и темы из state
    ↓
chat_manager.generate_chat_response()
    ├─→ Получение истории разговора
    ├─→ ErrorCorrector.detect_and_correct()
    ├─→ Формирование промпта
    └─→ OllamaClient.generate_response()
    ↓
Форматирование ответа с исправлениями
    ↓
chat_manager.save_message()
    ↓
Отправка ответа пользователю
```

---

## 🎨 Пользовательский интерфейс

### Меню ИИ-чата

```
🤖 ИИ Чат для практики английского

Ваш уровень: A1

Практикуйте разговорный английский с ИИ-помощником!
ИИ адаптируется под ваш уровень и поможет исправить ошибки.

[💬 Начать чат]  [📝 Выбрать тему]  [⚙️ Настройки]
[🔙 Главное меню]
```

### Темы разговора

- Общие темы (general)
- Повседневная жизнь (daily_life)
- Путешествия (travel)
- Бизнес (business)
- Технологии (technology)
- Культура (culture)
- Еда (food)
- Спорт (sports)
- Образование (education)
- Здоровье (health)

### Элементы управления

```
[❌ Завершить чат]  [📝 Сменить тему]  [⚙️ Настройки]
```

---

## 🔧 Технические детали

### Адаптация под уровень CEFR

| Уровень | Сложность | Словарь | Грамматика | Длина ответа |
|---------|-----------|---------|------------|--------------|
| A1 | very_simple | basic | present_simple | 10-20 слов |
| A2 | simple | elementary | basic_tenses | 15-30 слов |
| B1 | intermediate | intermediate | all_tenses | 20-40 слов |
| B2 | upper_intermediate | advanced | complex | 30-50 слов |
| C1 | advanced | sophisticated | native_like | 40-60 слов |
| C2 | proficient | native | native | 50-70 слов |

### Исправление ошибок

1. **Обнаружение ошибок:**
   - Грамматические ошибки
   - Орфографические ошибки
   - Ошибки в выборе слов

2. **Процесс исправления:**
   ```
   Пользователь: "I goed to shop"
       ↓
   ErrorCorrector.detect_and_correct()
       ↓
   CORRECTED: "I went to the shop"
   EXPLANATION: "Use 'went' (past tense of 'go'), not 'goed'"
       ↓
   Отображение исправления пользователю
   ```

3. **Сохранение исправлений:**
   - Оригинальное сообщение
   - Исправленная версия
   - Объяснение ошибок
   - Сохранение в `chat_history` таблице

### Управление контекстом

- **История разговора:** Последние 10 сообщений (настраивается)
- **Максимальная длина сообщения:** 500 символов
- **Формат истории:**
  ```
  Previous conversation:
  Student: Hello!
  Teacher: Hi! How are you today?
  Student: I am fine, thank you.
  Teacher: That's great! What did you do today?
  ```

---

## 📊 База данных

### Таблица `chat_history`

```sql
CREATE TABLE IF NOT EXISTS chat_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    message TEXT NOT NULL,
    response TEXT NOT NULL,
    cefr_level TEXT,
    topic TEXT,
    errors_detected TEXT,  -- JSON с информацией об ошибках
    corrections TEXT,      -- Исправленная версия
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);
```

### Методы работы с БД

- `get_chat_history(user_id, limit)` - Получение истории
- `save_chat_message(...)` - Сохранение сообщения
- `get_chat_statistics(user_id)` - Статистика чата

---

## ⚙️ Конфигурация

### Переменные окружения (.env)

```env
# Ollama настройки
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:3b
OLLAMA_TIMEOUT=30

# Параметры генерации
GENERATION_TEMPERATURE=0.7
GENERATION_MAX_TOKENS=200
GENERATION_TOP_P=0.9

# Настройки контекста
MAX_HISTORY_MESSAGES=10
MAX_MESSAGE_LENGTH=500

# Исправление ошибок
ENABLE_ERROR_CORRECTION=true
```

### Параметры генерации

- **Temperature (0.7):** Баланс между креативностью и точностью
- **Max Tokens (200):** Максимальная длина ответа
- **Top P (0.9):** Ядерная выборка для разнообразия

---

## 🚀 Улучшения и расширения

### Реализовано ✅

- [x] Базовая интеграция с Ollama
- [x] Адаптация под уровень CEFR
- [x] Исправление ошибок
- [x] Управление контекстом разговора
- [x] Выбор темы разговора
- [x] Сохранение истории чата
- [x] Статистика использования

### Планируется 🔄

- [ ] Потоковая генерация ответов (streaming)
- [ ] Голосовые сообщения
- [ ] Анализ прогресса пользователя
- [ ] Рекомендации на основе ошибок
- [ ] Интеграция с системой изучения слов
- [ ] Многопользовательские чаты
- [ ] Экспорт истории чата
- [ ] Персонализация стиля общения

### Возможные улучшения 💡

1. **Улучшение промптов:**
   - Более детальные инструкции для разных уровней
   - Специфичные промпты для каждой темы
   - Промпты для разных типов ошибок

2. **Аналитика:**
   - Отслеживание частых ошибок
   - Анализ прогресса по темам
   - Рекомендации для улучшения

3. **Интеграция с обучением:**
   - Автоматическое добавление слов из чата в словарь
   - Создание упражнений на основе ошибок
   - Связь с системой повторений (SRS)

4. **UX улучшения:**
   - Кнопки быстрых ответов
   - Подсказки по грамматике
   - Визуализация прогресса

---

## 🐛 Обработка ошибок

### Типичные ошибки и решения

1. **Ollama недоступен:**
   ```python
   if chat_manager is None:
       await callback.message.edit_text(
           "⚠️ ИИ-чат временно недоступен..."
       )
   ```

2. **Ошибка генерации ответа:**
   ```python
   if not result.get('success'):
       await message.answer("Извините, произошла ошибка...")
   ```

3. **Таймаут запроса:**
   - Настройка `OLLAMA_TIMEOUT=30`
   - Retry механизм (можно добавить)

4. **Ошибка сохранения:**
   - Логирование ошибки
   - Продолжение работы без сохранения

---

## 📈 Метрики и мониторинг

### Логирование

```python
logger.info("AI Chat initialized successfully")
logger.error(f"Failed to connect to Ollama: {e}")
logger.error(f"Error generating response: {e}")
```

### Статистика

- Количество сообщений в чате
- Количество обнаруженных ошибок
- Популярные темы
- Средняя длина разговора

---

## 🔐 Безопасность

### Текущие меры

1. **Валидация входных данных:**
   - Ограничение длины сообщения (500 символов)
   - Проверка наличия теста уровня

2. **Изоляция:**
   - Каждый пользователь имеет свою историю
   - Нет доступа к данным других пользователей

### Рекомендации

- Добавить rate limiting
- Валидация контента сообщений
- Защита от спама
- Мониторинг использования ресурсов

---

## 📝 Примеры использования

### Пример 1: Простой разговор (A1)

```
Пользователь: Hello!
ИИ: Hi! How are you today?

Пользователь: I goed to shop
ИИ: That's great! I'm glad you went shopping.
━━━━━━━━━━━━━━━━━━━━
✏️ Исправление:
Было: I goed to shop
Правильно: I went to the shop
💡 Use 'went' (past tense of 'go'), not 'goed'
```

### Пример 2: Разговор на тему (B1)

```
Тема: Travel
Пользователь: I want to visit Paris next year.
ИИ: That sounds wonderful! Paris is a beautiful city. 
What would you like to see there?
```

### Пример 3: Сложный разговор (B2)

```
Пользователь: I've been considering whether to pursue 
a master's degree or start working immediately.
ИИ: That's an important decision. Both paths have their 
advantages. What factors are most important to you in 
making this choice?
```

---

## 🎓 Образовательные возможности

### Адаптивное обучение

- ИИ подстраивается под уровень пользователя
- Постепенное усложнение
- Фокус на проблемных областях

### Обратная связь

- Мгновенное исправление ошибок
- Объяснение грамматических правил
- Предложения по улучшению

### Практика

- Разговорная практика 24/7
- Разные темы для разнообразия
- Естественные диалоги

---

## 📚 Документация API

### OllamaClient

```python
class OllamaClient:
    def check_connection() -> bool
    def generate_response(prompt, model, temperature, max_tokens) -> Optional[str]
    def stream_response(prompt, model) -> Generator
```

### ChatManager

```python
class ChatManager:
    def get_conversation_history(user_id, limit) -> List[Dict]
    def generate_chat_response(user_message, user_id, level, topic) -> Dict
    def save_message(user_id, message, response, level, topic, errors) -> bool
    def suggest_topic(level) -> Optional[str]
```

### ErrorCorrector

```python
class ErrorCorrector:
    def detect_and_correct(user_message, level) -> Dict
```

---

## ✅ Чеклист интеграции

- [x] Установка и настройка Ollama
- [x] Создание модуля `ai_chat.py`
- [x] Создание конфигурации `ai_chat_config.py`
- [x] Создание промптов `ai_chat_prompts.py`
- [x] Интеграция в `telegram_bot_v2.py`
- [x] Создание UI элементов (клавиатуры)
- [x] Настройка FSM состояний
- [x] Создание таблицы `chat_history` в БД
- [x] Реализация исправления ошибок
- [x] Тестирование базовой функциональности
- [ ] Тестирование на разных уровнях CEFR
- [ ] Оптимизация промптов
- [ ] Добавление метрик и аналитики

---

## 🎯 Заключение

ИИ-чат успешно интегрирован в бота и готов к использованию. Система обеспечивает:

✅ Адаптивное обучение под уровень пользователя  
✅ Автоматическое исправление ошибок  
✅ Естественные диалоги на разные темы  
✅ Сохранение истории и статистики  
✅ Удобный пользовательский интерфейс  

Система готова к дальнейшему развитию и улучшению!

---

**Дата создания:** 2025-12-31  
**Версия:** 1.0  
**Статус:** ✅ Реализовано и работает



