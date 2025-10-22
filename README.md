# iWarranty Bot

Telegram бот для управления заявками на ремонт устройств в сервисных центрах Еревана.

## 🚀 Статус проекта

**MVP версия** - Базовый функционал работает ✅

## 📋 Возможности

### Для клиентов:
- ✅ Регистрация в боте
- ✅ Выбор языка интерфейса (🇦🇲 🇷🇺 🇬🇧)
- 🔄 Создание заявки на ремонт (в разработке)
- 🔄 Просмотр статуса заявок
- 🔄 Чат с сервисным центром

### Для сервисных центров:
- ✅ Регистрация
- 🔄 Просмотр входящих заявок
- 🔄 Принятие/отклонение заявок
- 🔄 Обновление статуса ремонта
- 🔄 Чат с клиентами
- 🔄 Управление прайс-листом

### Для администраторов:
- 🔄 Управление пользователями
- 🔄 Управление сервисными центрами
- 🔄 Статистика системы

## 🛠 Технологический стек

**Backend:**
- Python 3.10+
- python-telegram-bot 22.5
- Flask 3.1.2
- gspread 6.2.1 (Google Sheets API)

**База данных (MVP):**
- Google Sheets (через API)

**База данных (Production):**
- PostgreSQL 15+ (планируется)

## 📦 Установка

### 1. Клонировать репозиторий

```bash
git clone https://github.com/grroots/iwarranty.git
cd iwarranty-bot
```

### 2. Создать виртуальное окружение

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows
```

### 3. Установить зависимости

```bash
pip install -r requirements.txt
```

### 4. Настроить Google Sheets API

1. Создайте проект в [Google Cloud Console](https://console.cloud.google.com/)
2. Включите Google Sheets API
3. Создайте Service Account
4. Скачайте JSON ключ
5. Поместите в `credentials/google_sheets_service_account.json`

### 5. Создать Google Spreadsheet

1. Создайте новую таблицу в Google Sheets
2. Дайте доступ Service Account (email из JSON)
3. Скопируйте ID таблицы из URL

### 6. Создать Telegram бота

1. Найдите [@BotFather](https://t.me/BotFather) в Telegram
2. Создайте нового бота: `/newbot`
3. Скопируйте токен

### 7. Настроить переменные окружения

Создайте файл `.env`:

```bash
cp .env.example .env
nano .env
```

Заполните:

```env
# Telegram Bot
TELEGRAM_BOT_TOKEN=your_bot_token_here

# Google Sheets
GOOGLE_SHEETS_SPREADSHEET_ID=your_spreadsheet_id_here
GOOGLE_SHEETS_CREDENTIALS_PATH=credentials/google_sheets_service_account.json

# Admin
ADMIN_TELEGRAM_IDS=your_telegram_id

# Development
DEV_POLLING=True
```

### 8. Запустить бота

```bash
python -m bot.main
```

## 📁 Структура проекта

```
iwarranty-bot/
├── bot/
│   ├── handlers/           # Обработчики команд
│   │   ├── common.py       # /start, /help, /language
│   │   ├── client.py       # Команды клиентов
│   │   ├── service_center.py
│   │   ├── admin.py
│   │   └── chat.py
│   ├── messages/           # Мультиязычные сообщения
│   │   ├── am.py          # Армянский
│   │   ├── ru.py          # Русский
│   │   └── en.py          # Английский
│   ├── config.py          # Конфигурация
│   ├── keyboards.py       # Клавиатуры
│   ├── states.py          # FSM состояния
│   ├── validators.py      # Валидация данных
│   └── main.py           # Точка входа
├── database/
│   └── google_sheets.py   # Работа с Google Sheets
├── utils/
│   └── logger.py          # Логирование
├── credentials/           # Service Account ключи
├── logs/                  # Логи приложения
├── .env                   # Переменные окружения (не в git!)
├── .env.example           # Пример настроек
├── .gitignore
├── requirements.txt
└── README.md
```

## 🔧 Разработка

### Режим разработки (polling)

```bash
# В .env установите:
DEV_POLLING=True

python -m bot.main
```

### Режим production (webhook)

```bash
# В .env установите:
DEV_POLLING=False
TELEGRAM_WEBHOOK_URL=https://yourdomain.com/webhook

python -m bot.main
```

## 📝 TODO

- [ ] Полная реализация создания заявки
- [ ] Обработчики для сервисных центров
- [ ] Чат между клиентом и СЦ
- [ ] Админ-панель
- [ ] Миграция на PostgreSQL
- [ ] Деплой на production сервер
- [ ] Тесты (pytest)
- [ ] CI/CD

## 📄 Лицензия

MIT License - см. файл [LICENSE](LICENSE)

## 👥 Авторы

- Ваше имя - [GitHub](https://github.com/your-username)

## 🤝 Contributing

Pull requests приветствуются! Для серьезных изменений сначала откройте issue.

## 📞 Поддержка

По вопросам: [@iwarranty_support](https://t.me/iwarranty_support)