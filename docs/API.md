# API Документация Warranty Bot

## Описание структуры данных

Этот документ описывает структуру данных, используемую в Google Sheets для хранения информации бота.

---

## Таблица 1: Users (Пользователи)

### Структура

| Столбец | Тип | Описание | Пример |
|---------|-----|----------|--------|
| A: user_id | string | Уникальный ID пользователя | `U-001` |
| B: telegram_id | integer | Telegram ID пользователя | `123456789` |
| C: username | string | Username в Telegram | `@john_doe` |
| D: first_name | string | Имя | `Джон` |
| E: last_name | string | Фамилия | `Доу` |
| F: phone | string | Номер телефона | `+37491234567` |
| G: language | string | Код языка | `am`, `ru`, `en` |
| H: role | string | Роль пользователя | `client`, `service_center`, `admin` |
| I: created_at | datetime | Дата регистрации | `2025-10-11 14:30:00` |
| J: is_active | boolean | Активен ли пользователь | `TRUE`, `FALSE` |
| K: consent_given | boolean | Согласие на обработку данных | `TRUE`, `FALSE` |
| L: consent_date | datetime | Дата согласия | `2025-10-11 14:30:00` |

### Примечания

- `user_id` генерируется автоматически при регистрации
- `telegram_id` - уникальный идентификатор из Telegram API
- `language` - по умолчанию `am` (армянский)
- `role` определяет права доступа в системе

---

## Таблица 2: ServiceCenters (Сервисные центры)

### Структура

| Столбец | Тип | Описание | Пример |
|---------|-----|----------|--------|
| A: center_id | string | ID сервисного центра | `SC-001` |
| B: name | string | Название СЦ | `iRepair Kentron` |
| C: telegram_id | integer | Telegram ID представителя СЦ | `987654321` |
| D: phone | string | Телефон СЦ | `+37410123456` |
| E: address | string | Адрес | `ул. Абовяна 10, Ереван` |
| F: district | string | Район обслуживания | `kentron` |
| G: tariff_plan | string | Тарифный план | `basic`, `standard`, `premium` |
| H: monthly_limit | integer | Лимит заявок в месяц | `10`, `50`, `150` |
| I: current_month_count | integer | Заявок в текущем месяце | `5` |
| J: is_active | boolean | Активен ли СЦ | `TRUE` |
| K: rating | float | Рейтинг (0-5) | `4.7` |
| L: created_at | datetime | Дата регистрации | `2025-09-01 10:00:00` |
| M: language | string | Предпочитаемый язык | `am`, `ru`, `en` |

### Тарифные планы

- **basic**: 10 заявок/мес, бесплатно
- **standard**: 50 заявок/мес, 5,000 AMD/мес
- **premium**: 150 заявок/мес, 10,000 AMD/мес

### Районы Еревана

Допустимые значения `district`:
- `kentron` - Кентрон
- `arabkir` - Арабкир
- `shengavit` - Шенгавит
- `malatia` - Малатия-Себастия
- `ajapnyak` - Аджапняк
- `davtashen` - Давташен
- `kanaker` - Канакер-Зейтун
- `nork` - Норк-Мараш
- `nubarashen` - Нубарашен
- `erebuni` - Эребуни
- `avan` - Аван
- `nor_nork` - Нор Норк

---

## Таблица 3: Requests (Заявки)

### Структура

| Столбец | Тип | Описание | Пример |
|---------|-----|----------|--------|
| A: request_id | string | ID заявки | `WB-20251011-A3F9` |
| B: client_telegram_id | integer | Telegram ID клиента | `123456789` |
| C: client_phone | string | Телефон клиента | `+37491234567` |
| D: device_type | string | Тип устройства | `smartphone`, `laptop`, `watch`, `headphones`, `other` |
| E: device_name | string | Название устройства | `iPhone 13 Pro` |
| F: problem_description | string | Описание проблемы | `Не включается после падения` |
| G: photos | string | URLs фото (через запятую) | `https://...,https://...` |
| H: expected_price | integer | Ожидаемая цена (AMD) | `15000` |
| I: district | string | Район | `kentron` |
| J: status | string | Статус заявки | `new`, `in_progress`, `waiting_client`, `completed`, `rejected` |
| K: service_center_id | string | ID назначенного СЦ | `SC-001` |
| L: service_center_telegram_id | integer | Telegram ID СЦ | `987654321` |
| M: created_at | datetime | Дата создания | `2025-10-11 14:30:00` |
| N: updated_at | datetime | Дата обновления | `2025-10-11 15:45:00` |
| O: completed_at | datetime | Дата завершения | `2025-10-15 12:00:00` |
| P: actual_price | integer | Фактическая цена | `18000` |
| Q: notes | string | Примечания СЦ | `Требуется замена экрана` |
| R: rejection_reason | string | Причина отклонения | `Нет запчастей` |

### Статусы заявок

- **new** 🆕 - Создана, ожидает обработки
- **in_progress** ⏳ - Принята СЦ, в работе
- **waiting_client** ⏸️ - Требуется действие клиента
- **completed** ✅ - Работа завершена
- **rejected** ❌ - Отклонена СЦ

### Типы устройств

- `smartphone` - Смартфон
- `laptop` - Ноутбук
- `tablet` - Планшет
- `watch` - Часы
- `headphones` - Наушники
- `other` - Другое

### Формат request_id

`WB-YYYYMMDD-XXXX`

где:
- `WB` - Warranty Bot
- `YYYYMMDD` - Дата создания
- `XXXX` - 4 случайных символа (hex)

Пример: `WB-20251011-A3F9`

---

## Таблица 4: PriceList (Прайс-лист)

### Структура

| Столбец | Тип | Описание | Пример |
|---------|-----|----------|--------|
| A: price_id | string | ID записи | `P-001` |
| B: device_type | string | Тип устройства | `smartphone` |
| C: service_type | string | Тип услуги | `screen_replacement` |
| D: service_name | string | Название услуги | `Замена экрана` |
| E: min_price | integer | Минимальная цена | `10000` |
| F: max_price | integer | Максимальная цена | `25000` |
| G: avg_price | integer | Средняя цена | `17500` |
| H: currency | string | Валюта | `AMD` |
| I: updated_at | datetime | Дата обновления | `2025-10-01 10:00:00` |
| J: notes | string | Примечания | `Зависит от модели` |

### Типы услуг

- `screen_replacement` - Замена экрана
- `battery_replacement` - Замена батареи
- `charging_port` - Ремонт порта зарядки
- `camera_repair` - Ремонт камеры
- `speaker_repair` - Ремонт динамика
- `microphone_repair` - Ремонт микрофона
- `water_damage` - Ремонт после воды
- `software_repair` - Программный ремонт
- `diagnostic` - Диагностика
- `other` - Другое

---

## Таблица 5: Chat (История чата)

### Структура

| Столбец | Тип | Описание | Пример |
|---------|-----|----------|--------|
| A: message_id | string | ID сообщения | `MSG-001` |
| B: request_id | string | ID заявки | `WB-20251011-A3F9` |
| C: sender_telegram_id | integer | Telegram ID отправителя | `123456789` |
| D: sender_type | string | Тип отправителя | `client`, `service_center` |
| E: message | string | Текст сообщения | `Когда будет готово?` |
| F: timestamp | datetime | Время отправки | `2025-10-11 15:30:00` |
| G: is_read | boolean | Прочитано | `TRUE`, `FALSE` |

### Примечания

- Хранятся все сообщения между клиентом и СЦ
- `sender_type` определяет, кто отправил сообщение
- `is_read` - статус прочтения (для будущего функционала)

---

## Таблица 6: Settings (Настройки)

### Структура

| Столбец | Тип | Описание | Пример |
|---------|-----|----------|--------|
| A: key | string | Ключ настройки | `bot_enabled` |
| B: value | string | Значение | `true` |
| C: description | string | Описание | `Бот включен/выключен` |
| D: updated_at | datetime | Дата обновления | `2025-10-11 10:00:00` |
| E: updated_by | string | Кем обновлено | `admin` |

### Основные настройки

- `bot_enabled` - Бот включен (`true`/`false`)
- `maintenance_mode` - Режим обслуживания (`true`/`false`)
- `max_photos_per_request` - Макс. фото на заявку (`3`)
- `default_language` - Язык по умолчанию (`am`)
- `support_chat_id` - ID чата поддержки
- `admin_notification_enabled` - Уведомления админам (`true`/`false`)

---

## API операции Google Sheets

### Класс GoogleSheetsDB

#### Методы для пользователей

```python
# Создать пользователя
create_user(telegram_id: int, username: str, first_name: str, 
            last_name: str = None, phone: str = None, 
            language: str = 'am', role: str = 'client') -> dict

# Получить пользователя по Telegram ID
get_user_by_telegram_id(telegram_id: int) -> dict

# Обновить пользователя
update_user(telegram_id: int, **kwargs) -> bool

# Удалить пользователя
delete_user(telegram_id: int) -> bool

# Получить всех пользователей
get_all_users(role: str = None) -> list
```

#### Методы для сервисных центров

```python
# Создать сервисный центр
create_service_center(name: str, telegram_id: int, phone: str,
                      address: str, district: str, 
                      tariff_plan: str = 'basic') -> dict

# Получить СЦ по Telegram ID
get_service_center_by_telegram_id(telegram_id: int) -> dict

# Получить СЦ по району
get_service_centers_by_district(district: str, 
                                is_active: bool = True) -> list

# Обновить СЦ
update_service_center(center_id: str, **kwargs) -> bool

# Увеличить счетчик заявок
increment_request_count(center_id: str) -> bool

# Сбросить месячный счетчик
reset_monthly_count(center_id: str) -> bool
```

#### Методы для заявок

```python
# Создать заявку
create_request(client_telegram_id: int, device_type: str,
               device_name: str, problem_description: str,
               expected_price: int, district: str,
               photos: list = None, client_phone: str = None) -> dict

# Получить заявку по ID
get_request_by_id(request_id: str) -> dict

# Получить заявки клиента
get_client_requests(telegram_id: int, status: str = None) -> list

# Получить заявки СЦ
get_service_center_requests(telegram_id: int, 
                            status: str = None) -> list

# Обновить статус заявки
update_request_status(request_id: str, new_status: str,
                     notes: str = None) -> bool

# Назначить СЦ на заявку
assign_service_center(request_id: str, center_id: str,
                     center_telegram_id: int) -> bool

# Завершить заявку
complete_request(request_id: str, actual_price: int = None,
                notes: str = None) -> bool

# Отклонить заявку
reject_request(request_id: str, reason: str) -> bool
```

#### Методы для чата

```python
# Добавить сообщение в чат
add_chat_message(request_id: str, sender_telegram_id: int,
                sender_type: str, message: str) -> dict

# Получить историю чата
get_chat_history(request_id: str, limit: int = 50) -> list

# Отметить сообщения как прочитанные
mark_messages_read(request_id: str, reader_telegram_id: int) -> bool
```

#### Методы для прайс-листа

```python
# Получить цены по типу устройства
get_prices_by_device(device_type: str) -> list

# Получить цены по типу услуги
get_prices_by_service(service_type: str) -> list

# Добавить/обновить цену
upsert_price(device_type: str, service_type: str,
            service_name: str, min_price: int,
            max_price: int, avg_price: int) -> dict
```

#### Служебные методы

```python
# Инициализировать таблицы
init_sheets() -> bool

# Проверить подключение
check_connection() -> bool

# Экспорт данных
export_data(sheet_name: str) -> list

# Получить статистику
get_statistics(start_date: str = None, end_date: str = None) -> dict
```

---

## Примеры использования

### Создание пользователя

```python
from database.google_sheets import GoogleSheetsDB

db = GoogleSheetsDB()

user = db.create_user(
    telegram_id=123456789,
    username='john_doe',
    first_name='Джон',
    last_name='Доу',
    phone='+37491234567',
    language='ru',
    role='client'
)

print(f"Создан пользователь: {user['user_id']}")
```

### Создание заявки

```python
request = db.create_request(
    client_telegram_id=123456789,
    device_type='smartphone',
    device_name='iPhone 13 Pro',
    problem_description='Не включается после падения, экран треснул',
    expected_price=15000,
    district='kentron',
    photos=['https://example.com/photo1.jpg'],
    client_phone='+37491234567'
)

print(f"Создана заявка: {request['request_id']}")
```

### Назначение СЦ

```python
# Получаем активные СЦ в районе
service_centers = db.get_service_centers_by_district('kentron')

if service_centers:
    sc = service_centers[0]  # Берем первый доступный
    
    # Назначаем СЦ
    db.assign_service_center(
        request_id='WB-20251011-A3F9',
        center_id=sc['center_id'],
        center_telegram_id=sc['telegram_id']
    )
    
    # Обновляем статус
    db.update_request_status(
        request_id='WB-20251011-A3F9',
        new_status='in_progress'
    )
```

### Добавление сообщения в чат

```python
message = db.add_chat_message(
    request_id='WB-20251011-A3F9',
    sender_telegram_id=123456789,
    sender_type='client',
    message='Когда будет готово?'
)

print(f"Сообщение добавлено: {message['message_id']}")
```

---

## Валидация данных

### Номер телефона

Формат: `+374XXXXXXXX` (9 цифр после +374)

```python
import re

def validate_phone(phone: str) -> bool:
    pattern = r'^\+374\d{8}
    return bool(re.match(pattern, phone))
```

### Цена

- Минимум: 0 AMD
- Максимум: 10,000,000 AMD
- Только целые числа

### Фото

- Максимум 3 фото на заявку
- Форматы: JPG, PNG
- Максимальный размер: 10 MB на фото

---

## Коды ошибок

| Код | Описание |
|-----|----------|
| `USER_NOT_FOUND` | Пользователь не найден |
| `SC_NOT_FOUND` | Сервисный центр не найден |
| `REQUEST_NOT_FOUND` | Заявка не найдена |
| `LIMIT_REACHED` | Достигнут месячный лимит |
| `INVALID_STATUS` | Недопустимый статус |
| `PERMISSION_DENIED` | Нет прав доступа |
| `VALIDATION_ERROR` | Ошибка валидации данных |
| `DB_CONNECTION_ERROR` | Ошибка подключения к БД |

---

## Changelog

### v1.0 (11.10.2025)
- Первая версия API
- Базовая структура таблиц
- CRUD операции для всех сущностей

---

**Дата последнего обновления**: 11 октября 2025  
**Версия API**: 1.0