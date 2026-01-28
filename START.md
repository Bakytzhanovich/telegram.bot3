# 🚀 Как запустить бота

## ✅ Быстрый запуск

### Вариант 1: Использовать скрипт управления (рекомендуется)
```bash
cd "/Users/nursatsohatbek/Desktop/Telegram bot"
./bot_manager.sh start
```

### Вариант 2: Запустить напрямую
```bash
cd "/Users/nursatsohatbek/Desktop/Telegram bot"
./start_bot.sh
```

### Вариант 3: Запустить вручную через Python
```bash
cd "/Users/nursatsohatbek/Desktop/Telegram bot"
source venv/bin/activate  # Активировать виртуальное окружение
python3 telegram_bot_v2.py
```

## 📋 Все команды управления

```bash
cd "/Users/nursatsohatbek/Desktop/Telegram bot"

# Проверить статус
./bot_manager.sh status

# Запустить бота
./bot_manager.sh start

# Остановить бота
./bot_manager.sh stop

# Перезапустить бота
./bot_manager.sh restart
```

## 💡 Автозапуск

Бот настроен на автоматический запуск при входе в систему. Если нужно отключить:

```bash
./bot_manager.sh uninstall
```

## 📝 Просмотр логов

```bash
# В реальном времени
tail -f bot.log

# Последние 50 строк
tail -50 bot.log

# Логи ошибок
tail -f bot_error.log
```

## ⚠️ Важно

- Это **Python проект**, не Node.js
- Не используйте `npm` команды
- Бот работает в фоне после запуска
- Можно закрыть терминал - бот продолжит работать

