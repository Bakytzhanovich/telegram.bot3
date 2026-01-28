#!/bin/bash

# Скрипт для запуска бота в фоне
# Автоматически перезапускает бота при сбоях

BOT_DIR="/Users/nursatsohatbek/Desktop/Telegram bot"
PID_FILE="$BOT_DIR/bot.pid"
LOG_FILE="$BOT_DIR/bot.log"
ERROR_LOG="$BOT_DIR/bot_error.log"

cd "$BOT_DIR"

# Функция для проверки, запущен ли бот
is_bot_running() {
    if [ -f "$PID_FILE" ]; then
        OLD_PID=$(cat "$PID_FILE")
        if ps -p "$OLD_PID" > /dev/null 2>&1; then
            # Проверяем, что это действительно наш процесс
            if ps -p "$OLD_PID" | grep -q "telegram_bot_v2.py"; then
                return 0
            fi
        fi
    fi
    
    # Проверяем через grep
    if ps aux | grep -v grep | grep -q "telegram_bot_v2.py"; then
        return 0
    fi
    
    return 1
}

# Если бот уже запущен, выходим
if is_bot_running; then
    echo "✅ Бот уже запущен"
    exit 0
fi

# Очищаем старый PID файл, если процесс не существует
if [ -f "$PID_FILE" ]; then
    OLD_PID=$(cat "$PID_FILE")
    if ! ps -p "$OLD_PID" > /dev/null 2>&1; then
        rm -f "$PID_FILE"
    fi
fi

# Запускаем бота в фоне
echo "$(date '+%Y-%m-%d %H:%M:%S') - Запуск бота..." >> "$LOG_FILE"
nohup "$BOT_DIR/venv/bin/python3" "$BOT_DIR/telegram_bot_v2.py" >> "$LOG_FILE" 2>> "$ERROR_LOG" &
BOT_PID=$!

# Сохраняем PID
echo $BOT_PID > "$PID_FILE"

# Проверяем, что процесс действительно запустился
sleep 2
if ps -p "$BOT_PID" > /dev/null 2>&1; then
    echo "✅ Бот запущен (PID: $BOT_PID)"
    echo "📝 Логи: tail -f $LOG_FILE"
else
    echo "❌ Ошибка запуска бота. Проверьте логи: $ERROR_LOG"
    rm -f "$PID_FILE"
    exit 1
fi

