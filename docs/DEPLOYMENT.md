# Руководство по развертыванию Warranty Bot

## Содержание

1. [Требования](#требования)
2. [Локальная разработка](#локальная-разработка)
3. [Production развертывание](#production-развертывание)
4. [Настройка Google Sheets](#настройка-google-sheets)
5. [Настройка Webhook](#настройка-webhook)
6. [Мониторинг и логи](#мониторинг-и-логи)
7. [Резервное копирование](#резервное-копирование)
8. [Troubleshooting](#troubleshooting)

---

## Требования

### Системные требования

- **Python**: 3.9 или выше
- **ОС**: Linux (Ubuntu 20.04/22.04 рекомендуется), macOS, Windows
- **RAM**: минимум 512 MB (рекомендуется 1 GB)
- **Диск**: минимум 500 MB свободного места

### Необходимые аккаунты

- Telegram Bot (токен от @BotFather)
- Google Cloud Platform (для Google Sheets API)
- VPS/Сервер с публичным IP (для production)
- Домен с SSL сертификатом (для webhook)

---

## Локальная разработка

### 1. Клонирование репозитория

```bash
git clone https://github.com/yourusername/warranty-bot.git
cd warranty-bot
```

### 2. Создание виртуального окружения

```bash
# Создаем виртуальное окружение
python3 -m venv venv

# Активируем (Linux/macOS)
source venv/bin/activate

# Активируем (Windows)
venv\Scripts\activate
```

### 3. Установка зависимостей

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Настройка переменных окружения

```bash
# Копируем пример
cp .env.example .env

# Редактируем .env
nano .env
```

Заполните обязательные параметры:

```env
# Telegram Bot
TELEGRAM_BOT_TOKEN=your_bot_token_here

# Google Sheets
GOOGLE_SHEETS_SPREADSHEET_ID=your_spreadsheet_id
GOOGLE_SERVICE_ACCOUNT_FILE=credentials/google_sheets_service_account.json

# Webhook (для локальной разработки можно оставить пустым)
WEBHOOK_URL=
WEBHOOK_PORT=8443

# Администраторы
ADMIN_IDS=123456789,987654321
```

### 5. Настройка Google Sheets API

1. Перейдите в [Google Cloud Console](https://console.cloud.google.com)
2. Создайте новый проект или выберите существующий
3. Включите Google Sheets API
4. Создайте Service Account:
   - IAM & Admin → Service Accounts → Create Service Account
   - Назовите его (например, "warranty-bot")
   - Создайте JSON ключ
5. Скачайте JSON файл и поместите в `credentials/google_sheets_service_account.json`
6. Создайте новую Google таблицу
7. Скопируйте её ID из URL (между `/d/` и `/edit`)
8. Предоставьте доступ Service Account к таблице:
   - Откройте таблицу
   - Share → добавьте email Service Account
   - Дайте права Editor

### 6. Создание структуры директорий

```bash
# Создаем необходимые папки
mkdir -p logs credentials
```

### 7. Запуск бота в режиме polling

```bash
# Для разработки используем polling (без webhook)
python -m bot.main --mode polling
```

Бот должен запуститься и вывести сообщение:

```
INFO - Bot started in polling mode
INFO - Bot username: @your_bot_name
```

---

## Production развертывание

### 1. Подготовка сервера (Ubuntu 22.04)

```bash
# Обновляем систему
sudo apt update && sudo apt upgrade -y

# Устанавливаем зависимости
sudo apt install -y python3 python3-pip python3-venv nginx certbot python3-certbot-nginx git

# Создаем пользователя для бота
sudo useradd -m -s /bin/bash botuser
sudo su - botuser
```

### 2. Установка приложения

```bash
# Клонируем репозиторий
cd /home/botuser
git clone https://github.com/yourusername/warranty-bot.git
cd warranty-bot

# Создаем виртуальное окружение
python3 -m venv venv
source venv/bin/activate

# Устанавливаем зависимости
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn
```

### 3. Настройка переменных окружения

```bash
# Копируем файл
cp .env.example .env

# Редактируем (используйте nano или vim)
nano .env
```

Заполните production параметры:

```env
# Environment
ENVIRONMENT=production

# Telegram Bot
TELEGRAM_BOT_TOKEN=your_production_token

# Webhook
WEBHOOK_URL=https://iwarranty.am/webhook
WEBHOOK_PORT=8443

# Google Sheets
GOOGLE_SHEETS_SPREADSHEET_ID=your_spreadsheet_id
GOOGLE_SERVICE_ACCOUNT_FILE=/home/botuser/warranty-bot/credentials/google_sheets_service_account.json

# Logging
LOG_LEVEL=INFO
LOG_FILE=/home/botuser/warranty-bot/logs/bot.log
```

### 4. Загрузка Service Account credentials

```bash
# Создаем директорию
mkdir -p credentials

# Копируем JSON файл на сервер
# Используйте scp с локального компьютера:
# scp google_sheets_service_account.json botuser@your-server:/home/botuser/warranty-bot/credentials/

# Или создайте файл вручную:
nano credentials/google_sheets_service_account.json
# Вставьте содержимое JSON файла

# Устанавливаем правильные права
chmod 600 credentials/google_sheets_service_account.json
```

### 5. Настройка systemd сервиса

```bash
# Выходим из пользователя botuser
exit

# Создаем systemd unit файл
sudo nano /etc/systemd/system/warranty-bot.service
```

Содержимое файла:

```ini
[Unit]
Description=Warranty Bot Telegram Application
After=network.target

[Service]
Type=simple
User=botuser
WorkingDirectory=/home/botuser/warranty-bot
Environment="PATH=/home/botuser/warranty-bot/venv/bin"
ExecStart=/home/botuser/warranty-bot/venv/bin/gunicorn \
    --bind 127.0.0.1:8443 \
    --workers 2 \
    --timeout 60 \
    --access-logfile /home/botuser/warranty-bot/logs/access.log \
    --error-logfile /home/botuser/warranty-bot/logs/error.log \
    bot.main:app

Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Активируем и запускаем:

```bash
sudo systemctl daemon-reload
sudo systemctl enable warranty-bot
sudo systemctl start warranty-bot

# Проверяем статус
sudo systemctl status warranty-bot
```

### 6. Настройка Nginx

```bash
# Создаем конфигурацию Nginx
sudo nano /etc/nginx/sites-available/warranty-bot
```

Содержимое:

```nginx
server {
    listen 80;
    server_name iwarranty.am www.iwarranty.am;

    # Редирект на HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name iwarranty.am www.iwarranty.am;

    # SSL сертификаты (будут созданы certbot)
    ssl_certificate /etc/letsencrypt/live/iwarranty.am/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/iwarranty.am/privkey.pem;
    
    # SSL настройки
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    # Логи
    access_log /var/log/nginx/warranty-bot-access.log;
    error_log /var/log/nginx/warranty-bot-error.log;

    # Webhook endpoint
    location /webhook {
        proxy_pass http://127.0.0.1:8443;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Таймауты
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # Health check endpoint
    location /health {
        proxy_pass http://127.0.0.1:8443;
        access_log off;
    }
}
```

Активируем конфигурацию:

```bash
# Создаем символическую ссылку
sudo ln -s /etc/nginx/sites-available/warranty-bot /etc/nginx/sites-enabled/

# Тестируем конфигурацию
sudo nginx -t

# Перезапускаем Nginx
sudo systemctl restart nginx
```

### 7. Получение SSL сертификата

```bash
# Получаем сертификат от Let's Encrypt
sudo certbot --nginx -d iwarranty.am -d www.iwarranty.am

# Следуйте инструкциям certbot
# Выберите опцию redirect HTTP to HTTPS

# Проверяем автообновление
sudo certbot renew --dry-run
```

### 8. Установка webhook

```bash
# Активируем виртуальное окружение
su - botuser
cd /home/botuser/warranty-bot
source venv/bin/activate

# Устанавливаем webhook
python scripts/setup_webhook.py set --url https://iwarranty.am/webhook

# Проверяем
python scripts/setup_webhook.py info
```

Ожидаемый вывод:

```
✅ Информация о webhook:
  URL: https://iwarranty.am/webhook
  Pending updates: 0
  Max connections: 40
  Allowed updates: ['message', 'callback_query', 'edited_message']

✅ Ошибок нет
```

---

## Настройка Google Sheets

### Структура таблицы

Бот автоматически создаст следующие листы при первом запуске:

1. **Users** - Пользователи
2. **ServiceCenters** - Сервисные центры
3. **Requests** - Заявки
4. **PriceList** - Прайс-лист
5. **Chat** - История чата
6. **Settings** - Настройки

### Ручная настройка (опционально)

Если автоматическое создание не сработало:

```bash
# Запустите скрипт инициализации
python -c "from database.google_sheets import GoogleSheetsDB; db = GoogleSheetsDB(); db.init_sheets()"
```

---

## Настройка Webhook

### Проверка webhook

```bash
# Получить информацию
python scripts/setup_webhook.py info

# Установить webhook
python scripts/setup_webhook.py set --url https://iwarranty.am/webhook

# Удалить webhook (для переключения на polling)
python scripts/setup_webhook.py delete
```

### Тестирование webhook

```bash
# Отправьте сообщение боту в Telegram
# Проверьте логи
sudo journalctl -u warranty-bot -f

# Или файл логов
tail -f /home/botuser/warranty-bot/logs/bot.log
```

---

## Мониторинг и логи

### Просмотр логов

```bash
# Логи systemd сервиса
sudo journalctl -u warranty-bot -f

# Логи приложения
tail -f /home/botuser/warranty-bot/logs/bot.log

# Логи Nginx
sudo tail -f /var/log/nginx/warranty-bot-error.log

# Логи Gunicorn
tail -f /home/botuser/warranty-bot/logs/error.log
```

### Мониторинг статуса

```bash
# Статус сервиса
sudo systemctl status warranty-bot

# Проверка процесса
ps aux | grep gunicorn

# Проверка портов
sudo netstat -tlnp | grep 8443
```

### Health Check

```bash
# Проверка доступности
curl http://localhost:8443/health

# Проверка через Nginx
curl https://iwarranty.am/health
```

---

## Резервное копирование

### Автоматическое резервное копирование Google Sheets

Создайте скрипт:

```bash
nano /home/botuser/backup.sh
```

Содержимое:

```bash
#!/bin/bash

BACKUP_DIR="/home/botuser/backups"
DATE=$(date +%Y%m%d_%H%M%S)

# Создаем директорию если её нет
mkdir -p $BACKUP_DIR

# Экспортируем переменные окружения
export $(cat /home/botuser/warranty-bot/.env | xargs)

# Создаем backup (используя Google Sheets API)
cd /home/botuser/warranty-bot
source venv/bin/activate
python -c "
from database.google_sheets import GoogleSheetsDB
import json
import os

db = GoogleSheetsDB()
backup_data = {
    'users': db.get_all_users(),
    'service_centers': db.get_all_service_centers(),
    'requests': db.get_all_requests(),
}

backup_file = f'/home/botuser/backups/backup_{os.environ.get(\"DATE\")}.json'
with open(backup_file, 'w', encoding='utf-8') as f:
    json.dump(backup_data, f, ensure_ascii=False, indent=2)

print(f'Backup created: {backup_file}')
"

# Удаляем backup старше 30 дней
find $BACKUP_DIR -name "backup_*.json" -mtime +30 -delete

echo "Backup completed: $DATE"
```

Настройка cron:

```bash
chmod +x /home/botuser/backup.sh

# Добавляем в crontab
crontab -e

# Добавьте строку (backup каждый день в 3:00)
0 3 * * * /home/botuser/backup.sh >> /home/botuser/backups/backup.log 2>&1
```

---

## Troubleshooting

### Бот не отвечает

1. **Проверьте статус сервиса:**
   ```bash
   sudo systemctl status warranty-bot
   ```

2. **Проверьте логи:**
   ```bash
   sudo journalctl -u warranty-bot -n 50
   ```

3. **Проверьте webhook:**
   ```bash
   python scripts/setup_webhook.py info
   ```

### Ошибки Google Sheets

1. **Permission denied:**
   - Проверьте права Service Account в Google Sheets
   - Убедитесь, что email Service Account добавлен в Share

2. **Quota exceeded:**
   - Google Sheets API имеет лимиты
   - Оптимизируйте запросы или используйте кэширование

### Проблемы с SSL

1. **Сертификат не обновляется:**
   ```bash
   sudo certbot renew --force-renewal
   sudo systemctl restart nginx
   ```

2. **Webhook не работает:**
   - Убедитесь, что используется HTTPS
   - Проверьте, что сертификат валидный

### Высокая нагрузка

1. **Увеличьте количество workers:**
   ```bash
   sudo nano /etc/systemd/system/warranty-bot.service
   # Измените --workers 2 на --workers 4
   sudo systemctl daemon-reload
   sudo systemctl restart warranty-bot
   ```

2. **Оптимизируйте базу данных:**
   - Используйте кэширование
   - Минимизируйте запросы к Google Sheets

---

## Обновление бота

```bash
# Останавливаем сервис
sudo systemctl stop warranty-bot

# Переходим в директорию
su - botuser
cd /home/botuser/warranty-bot

# Делаем backup
cp -r . ../warranty-bot-backup-$(date +%Y%m%d)

# Получаем обновления
git pull origin main

# Обновляем зависимости
source venv/bin/activate
pip install -r requirements.txt --upgrade

# Выходим и запускаем сервис
exit
sudo systemctl start warranty-bot

# Проверяем статус
sudo systemctl status warranty-bot
```

---

## Контакты и поддержка

- **Email**: support@iwarranty.am
- **Telegram**: @warranty_bot_support
- **GitHub**: https://github.com/yourusername/warranty-bot

---

**Дата последнего обновления**: 11 октября 2025  
**Версия документа**: 1.0