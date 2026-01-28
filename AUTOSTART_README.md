# 🤖 Автозапуск Telegram бота

Бот настроен для постоянной работы через macOS launchd. Он будет автоматически запускаться при загрузке системы и автоматически перезапускаться при сбоях.

## 📋 Управление ботом

Используйте скрипт `bot_manager.sh` для управления:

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

# Переустановить автозапуск (если нужно)
./bot_manager.sh install

# Удалить автозапуск
./bot_manager.sh uninstall
```

## ✅ Что было настроено:

1. **Создан plist файл** (`com.telegram.bot.plist`) для launchd
2. **Скопирован в** `~/Library/LaunchAgents/`
3. **Автозапуск активирован** - бот запускается автоматически
4. **KeepAlive включен** - бот автоматически перезапускается при сбоях
5. **Логи сохраняются** в `bot.log` и `bot_error.log`

## 🔍 Проверка работы

### Проверить статус:
```bash
./bot_manager.sh status
```

### Посмотреть логи в реальном времени:
```bash
tail -f bot.log
```

### Проверить через launchctl:
```bash
launchctl list | grep com.telegram.bot
```

## 🎯 Преимущества:

- ✅ **Автозапуск** при загрузке системы
- ✅ **Автоматический перезапуск** при сбоях
- ✅ **Работает в фоне** - не нужно держать терминал открытым
- ✅ **Логи сохраняются** для отладки
- ✅ **Удобное управление** через скрипт

## ⚠️ Важно:

- Бот будет работать **постоянно**, даже если вы закроете терминал
- Для остановки используйте `./bot_manager.sh stop`
- Логи можно найти в файлах `bot.log` и `bot_error.log`
- При перезагрузке компьютера бот запустится автоматически

## 🐛 Решение проблем:

### Бот не запускается:
```bash
# Проверить логи ошибок
cat bot_error.log

# Переустановить автозапуск
./bot_manager.sh uninstall
./bot_manager.sh install
```

### Остановить все процессы бота:
```bash
pkill -f telegram_bot_v2.py
./bot_manager.sh stop
```

### Проверить, что Python доступен:
```bash
/Users/nursatsohatbek/Desktop/Telegram bot/venv/bin/python3 --version
```

