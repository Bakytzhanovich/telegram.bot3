#!/bin/bash

# Watchdog скрипт - проверяет и перезапускает бота при сбоях
# Запускается через cron каждые 5 минут

BOT_DIR="/Users/nursatsohatbek/Desktop/Telegram bot"
PID_FILE="$BOT_DIR/bot.pid"
LOG_FILE="$BOT_DIR/bot.log"
WATCHDOG_LOG="$BOT_DIR/watchdog.log"

cd "$BOT_DIR"

# Функция логирования
log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" >> "$WATCHDOG_LOG"
}

# Проверяем, запущен ли бот
check_bot() {
    # Проверяем через PID файл
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            # Проверяем, что это действительно наш процесс
            if ps -p "$PID" | grep -q "telegram_bot_v2.py"; then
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

# Если бот не запущен, запускаем
if ! check_bot; then
    log "⚠️  Бот не запущен! Запускаю..."
    "$BOT_DIR/start_bot.sh" >> "$WATCHDOG_LOG" 2>&1
    
    # Проверяем через 5 секунд
    sleep 5
    if check_bot; then
        log "✅ Бот успешно перезапущен"
    else
        log "❌ Не удалось запустить бота"
    fi
else
    # Бот работает, проверяем его здоровье (опционально)
    log "✅ Бот работает нормально"
fi

