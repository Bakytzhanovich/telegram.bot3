#!/bin/bash

# Скрипт для управления Telegram ботом через launchd
# Использование: ./bot_manager.sh [start|stop|restart|status]

BOT_DIR="/Users/nursatsohatbek/Desktop/Telegram bot"
PLIST_FILE="$HOME/Library/LaunchAgents/com.telegram.bot.plist"
SERVICE_NAME="com.telegram.bot"

cd "$BOT_DIR"

case "$1" in
    start)
        echo "🚀 Запуск бота..."
        # Пробуем запустить через launchd, если не получается - через nohup
        if [ -f "$PLIST_FILE" ]; then
            if launchctl load "$PLIST_FILE" 2>/dev/null || launchctl start "$SERVICE_NAME" 2>/dev/null; then
                sleep 2
                if ps aux | grep -E "telegram_bot_v2.py" | grep -v grep > /dev/null; then
                    echo "✅ Бот запущен через launchd!"
                else
                    echo "⚠️  launchd не запустил бота, используем альтернативный метод..."
                    "$BOT_DIR/start_bot.sh"
                fi
            else
                echo "⚠️  Не удалось запустить через launchd, используем альтернативный метод..."
                "$BOT_DIR/start_bot.sh"
            fi
        else
            echo "⚠️  launchd конфигурация не найдена, используем альтернативный метод..."
            "$BOT_DIR/start_bot.sh"
        fi
        ;;
    stop)
        echo "🛑 Остановка бота..."
        # Останавливаем через launchd
        launchctl unload "$PLIST_FILE" 2>/dev/null || launchctl stop "$SERVICE_NAME" 2>/dev/null
        
        # Останавливаем через PID файл (если запущен через start_bot.sh)
        if [ -f "$BOT_DIR/bot.pid" ]; then
            PID=$(cat "$BOT_DIR/bot.pid")
            if ps -p "$PID" > /dev/null 2>&1; then
                kill "$PID" 2>/dev/null
                echo "✅ Остановлен процесс (PID: $PID)"
            fi
            rm -f "$BOT_DIR/bot.pid"
        fi
        
        # Останавливаем все процессы бота
        pkill -f "telegram_bot_v2.py" 2>/dev/null
        echo "✅ Бот остановлен!"
        ;;
    restart)
        echo "🔄 Перезапуск бота..."
        launchctl unload "$PLIST_FILE" 2>/dev/null
        sleep 2
        launchctl load "$PLIST_FILE" 2>/dev/null || launchctl start "$SERVICE_NAME"
        echo "✅ Бот перезапущен!"
        ;;
    status)
        echo "📊 Статус бота:"
        
        # Проверяем процессы
        BOT_PROCESSES=$(ps aux | grep -i "telegram_bot_v2.py" | grep -v grep)
        
        if [ -n "$BOT_PROCESSES" ]; then
            echo "✅ Бот работает!"
            echo ""
            echo "📋 Активные процессы:"
            echo "$BOT_PROCESSES"
        else
            echo "❌ Бот не запущен"
        fi
        
        # Проверяем launchd
        if launchctl list | grep -q "$SERVICE_NAME"; then
            echo ""
            echo "📦 launchd статус:"
            launchctl list | grep "$SERVICE_NAME"
        fi
        
        # Проверяем PID файл
        if [ -f "$BOT_DIR/bot.pid" ]; then
            PID=$(cat "$BOT_DIR/bot.pid")
            if ps -p "$PID" > /dev/null 2>&1; then
                echo ""
                echo "📝 PID файл: $PID (активен)"
            else
                echo ""
                echo "⚠️  PID файл существует, но процесс не найден"
            fi
        fi
        
        echo ""
        echo "📝 Последние логи (tail -20):"
        if [ -f "$BOT_DIR/bot.log" ]; then
            tail -20 "$BOT_DIR/bot.log"
        else
            echo "   Лог файл не найден"
        fi
        ;;
    install)
        echo "📦 Установка автозапуска..."
        if [ ! -f "$BOT_DIR/com.telegram.bot.plist" ]; then
            echo "❌ Файл com.telegram.bot.plist не найден в $BOT_DIR"
            exit 1
        fi
        
        mkdir -p "$HOME/Library/LaunchAgents"
        cp "$BOT_DIR/com.telegram.bot.plist" "$PLIST_FILE"
        echo "✅ Файл скопирован в $PLIST_FILE"
        
        launchctl load "$PLIST_FILE"
        echo "✅ Автозапуск установлен и активирован!"
        echo ""
        echo "💡 Бот будет автоматически запускаться при загрузке системы"
        echo "💡 Используйте './bot_manager.sh status' для проверки статуса"
        ;;
    uninstall)
        echo "🗑️  Удаление автозапуска..."
        launchctl unload "$PLIST_FILE" 2>/dev/null
        rm -f "$PLIST_FILE"
        echo "✅ Автозапуск удален!"
        ;;
    *)
        echo "Использование: $0 {start|stop|restart|status|install|uninstall}"
        echo ""
        echo "Команды:"
        echo "  install   - Установить автозапуск (первый раз)"
        echo "  start     - Запустить бота"
        echo "  stop      - Остановить бота"
        echo "  restart   - Перезапустить бота"
        echo "  status    - Показать статус бота"
        echo "  uninstall - Удалить автозапуск"
        exit 1
        ;;
esac

exit 0

