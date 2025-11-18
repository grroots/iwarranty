"""
bot/keyboards.py
Клавиатуры для бота (inline и reply)
"""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from typing import List, Dict
from bot.config import Config


def get_language_keyboard():
    """Клавиатура выбора языка"""
    keyboard = [
        [
            InlineKeyboardButton("🇦🇲 Հայերեն", callback_data="lang_am"),
            InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru"),
        ],
        [
            InlineKeyboardButton("🇬🇧 English", callback_data="lang_en"),
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_registration_type_keyboard(lang='am'):
    """Клавиатура выбора типа регистрации"""
    from bot.messages import get_messages
    msg = get_messages(lang)
    
    keyboard = [
        [InlineKeyboardButton(msg.BTN_CLIENT, callback_data="register_client")],
        [InlineKeyboardButton(msg.BTN_SERVICE_CENTER, callback_data="register_sc")]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_main_menu_keyboard(role: str, lang='am'):
    """Главное меню в зависимости от роли"""
    from bot.messages import get_messages
    msg = get_messages(lang)
    
    if role == Config.UserRole.CLIENT:
        keyboard = [
            [KeyboardButton(msg.BTN_NEW_REQUEST)],
            [KeyboardButton(msg.BTN_MY_REQUESTS), KeyboardButton(msg.BTN_FIND_SERVICE)],
        ]
    elif role == Config.UserRole.SERVICE_CENTER:
        keyboard = [
            [KeyboardButton(msg.BTN_ACTIVE_REQUESTS)],
            [KeyboardButton(msg.BTN_MY_STATS), KeyboardButton(msg.BTN_PRICE_LIST)],
        ]
    else:
        keyboard = [[KeyboardButton("/help")]]
    
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def get_device_type_keyboard(lang='am'):
    """Клавиатура выбора типа устройства"""
    from bot.messages import get_messages
    msg = get_messages(lang)
    
    keyboard = [
        [
            InlineKeyboardButton(msg.DEVICE_SMARTPHONE, callback_data="device_smartphone"),
            InlineKeyboardButton(msg.DEVICE_TABLET, callback_data="device_tablet"),
        ],
        [
            InlineKeyboardButton(msg.DEVICE_LAPTOP, callback_data="device_laptop"),
            InlineKeyboardButton(msg.DEVICE_TV, callback_data="device_tv"),
        ],
        [
            InlineKeyboardButton(msg.DEVICE_SMARTWATCH, callback_data="device_smartwatch"),
            InlineKeyboardButton(msg.DEVICE_HEADPHONES, callback_data="device_headphones"),
        ],
        [
            InlineKeyboardButton(msg.DEVICE_CAMERA, callback_data="device_camera"),
            InlineKeyboardButton(msg.DEVICE_OTHER, callback_data="device_other"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


def get_photo_upload_keyboard(current_count: int, lang='am'):
    """Клавиатура для загрузки фотографий"""
    from bot.messages import get_messages
    msg = get_messages(lang)
    
    keyboard = []
    
    if current_count > 0:
        keyboard.append([InlineKeyboardButton(
            f"{msg.BTN_DONE_PHOTOS} ({current_count}/{Config.MAX_PHOTO_COUNT})", 
            callback_data="photos_done"
        )])
    
    keyboard.append([InlineKeyboardButton(msg.BTN_SKIP_PHOTOS, callback_data="photos_skip")])
    keyboard.append([InlineKeyboardButton(msg.BTN_CANCEL, callback_data="request_cancel")])
    
    return InlineKeyboardMarkup(keyboard)


def get_district_keyboard(lang='am', db=None):
    """
    Клавиатура выбора района Еревана
    
    ✅ ИСПРАВЛЕНО: Динамическая загрузка из Google Sheets вместо захардкоженных значений
    
    Args:
        lang: Язык интерфейса ('am', 'ru', 'en')
        db: Экземпляр GoogleSheetsDB (если None, используются захардкоженные значения для совместимости)
    """
    from bot.messages import get_messages
    import logging
    
    logger = logging.getLogger(__name__)
    msg = get_messages(lang)
    
    keyboard = []
    
    if db:
        # ✅ НОВОЕ: Динамическая загрузка из БД
        try:
            districts_data = db.get_all_districts()
            
            if districts_data:
                # Определяем какое поле использовать для названия
                name_field = f'name_{lang}'
                
                # По 2 кнопки в ряд
                for i in range(0, len(districts_data), 2):
                    row = []
                    for j in range(2):
                        if i + j < len(districts_data):
                            district = districts_data[i + j]
                            # Берем название на нужном языке
                            display_name = district.get(name_field, district.get('name_en', 'Unknown'))
                            # Используем district_id как callback_data
                            district_id = district.get('district_id', '')
                            
                            row.append(InlineKeyboardButton(
                                display_name, 
                                callback_data=f"district_{district_id}"
                            ))
                    keyboard.append(row)
            else:
                # Если БД пустая - используем захардкоженные
                logger.warning("Districts table is empty, using hardcoded values")
                keyboard = _get_hardcoded_districts_keyboard(lang, msg)
        except Exception as e:
            logger.error(f"Error loading districts from DB: {e}")
            # При ошибке БД - используем захардкоженные
            keyboard = _get_hardcoded_districts_keyboard(lang, msg)
    else:
        # ⚠️ FALLBACK: Если db не передан - используем старый способ
        keyboard = _get_hardcoded_districts_keyboard(lang, msg)
    
    # Добавляем кнопку отмены
    keyboard.append([InlineKeyboardButton(msg.BTN_CANCEL, callback_data="request_cancel")])
    
    return InlineKeyboardMarkup(keyboard)


def _get_hardcoded_districts_keyboard(lang='am', msg=None):
    """
    FALLBACK: Захардкоженные районы для обратной совместимости
    Используется только если БД недоступна
    """
    if msg is None:
        from bot.messages import get_messages
        msg = get_messages(lang)
    
    districts = [
        (msg.DISTRICT_KENTRON, "D001"),           # Кентрон
        (msg.DISTRICT_AJAPNYAK, "D002"),          # Аджапняк  
        (msg.DISTRICT_MALATIA_SEBASTIA, "D003"),  # Малатия-Себастия
        (msg.DISTRICT_SHENGAVIT, "D004"),         # Шенгавит
        (msg.DISTRICT_NORK_MARASH, "D005"),       # Норк-Мараш
        (msg.DISTRICT_DAVTASHEN, "D006"),         # Давташен
        (msg.DISTRICT_KANAKER_ZEYTUN, "D007"),    # Канакер-Зейтун
        (msg.DISTRICT_EREBUNI, "D008"),           # Эребуни
        (msg.DISTRICT_NUBARASHEN, "D009"),        # Нубарашен
        (msg.DISTRICT_ARABKIR, "D010"),           # Арабкир
        (msg.DISTRICT_AVAN, "D011"),              # Аван
        (msg.DISTRICT_NOR_NORK, "D012"),          # Норк (Nor Nork)
    ]
    
    keyboard = []
    # По 2 кнопки в ряд
    for i in range(0, len(districts), 2):
        row = []
        for j in range(2):
            if i + j < len(districts):
                display_name, district_id = districts[i + j]
                row.append(InlineKeyboardButton(
                    display_name, 
                    callback_data=f"district_{district_id}"
                ))
        keyboard.append(row)
    
    return keyboard



    return InlineKeyboardMarkup(keyboard)


def get_service_centers_keyboard(service_centers: List[Dict], lang='am'):
    """Клавиатура выбора сервисного центра"""
    from bot.messages import get_messages
    msg = get_messages(lang)
    
    keyboard = []
    
    for sc in service_centers:
        button_text = f"🔧 {sc['name']}"
        keyboard.append([InlineKeyboardButton(
            button_text, 
            callback_data=f"select_sc_{sc['telegram_id']}"
        )])
    
    keyboard.append([InlineKeyboardButton(msg.BTN_BACK, callback_data="back_to_districts")])
    keyboard.append([InlineKeyboardButton(msg.BTN_CANCEL, callback_data="request_cancel")])
    
    return InlineKeyboardMarkup(keyboard)


def get_request_confirm_keyboard(lang='am'):
    """Клавиатура подтверждения заявки"""
    from bot.messages import get_messages
    msg = get_messages(lang)
    
    keyboard = [
        [
            InlineKeyboardButton(msg.BTN_CONFIRM, callback_data="confirm_request"),
            InlineKeyboardButton(msg.BTN_CANCEL, callback_data="request_cancel"),
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_my_requests_keyboard(requests: List[Dict], lang='am'):
    """Клавиатура списка заявок пользователя"""
    from bot.messages import get_messages
    msg = get_messages(lang)
    
    keyboard = []
    
    for req in requests:
        status_emoji = _get_status_emoji(req['status'])
        button_text = f"{status_emoji} {req['request_id']} - {req['device_brand']} {req['device_model']}"
        keyboard.append([InlineKeyboardButton(
            button_text, 
            callback_data=f"view_request_{req['request_id']}"
        )])
    
    return InlineKeyboardMarkup(keyboard)


def get_request_details_keyboard(request_id: str, role: str, status: str, lang='am'):
    """Клавиатура деталей заявки"""
    from bot.messages import get_messages
    msg = get_messages(lang)
    
    keyboard = []
    
    if role == Config.UserRole.SERVICE_CENTER:
        # Кнопки для СЦ
        if status == Config.RequestStatus.NEW:
            keyboard.append([
                InlineKeyboardButton(msg.BTN_ACCEPT, callback_data=f"accept_{request_id}"),
                InlineKeyboardButton(msg.BTN_REJECT, callback_data=f"reject_{request_id}"),
            ])
        elif status in [Config.RequestStatus.ACCEPTED, Config.RequestStatus.DIAGNOSTICS, 
                       Config.RequestStatus.WAITING_APPROVAL, Config.RequestStatus.IN_REPAIR]:
            keyboard.append([
                InlineKeyboardButton(msg.BTN_UPDATE_STATUS, callback_data=f"update_status_{request_id}")
            ])
        
        keyboard.append([
            InlineKeyboardButton(msg.BTN_CHAT, callback_data=f"chat_{request_id}")
        ])
    
    elif role == Config.UserRole.CLIENT:
        # Кнопки для клиента
        if status not in [Config.RequestStatus.COMPLETED, Config.RequestStatus.CANCELLED, Config.RequestStatus.REJECTED]:
            keyboard.append([
                InlineKeyboardButton(msg.BTN_CHAT, callback_data=f"chat_{request_id}")
            ])
        
        if status == Config.RequestStatus.NEW:
            keyboard.append([
                InlineKeyboardButton(msg.BTN_CANCEL, callback_data=f"cancel_request_{request_id}")
            ])
    
    keyboard.append([InlineKeyboardButton(msg.BTN_BACK, callback_data="back_to_requests")])
    
    return InlineKeyboardMarkup(keyboard)


def get_status_update_keyboard(request_id: str, current_status: str, lang='am'):
    """Клавиатура обновления статуса заявки"""
    from bot.messages import get_messages
    msg = get_messages(lang)
    
    # Доступные переходы статусов
    status_transitions = {
        Config.RequestStatus.ACCEPTED: [
            (Config.RequestStatus.DIAGNOSTICS, msg.STATUS_DIAGNOSTICS),
        ],
        Config.RequestStatus.DIAGNOSTICS: [
            (Config.RequestStatus.WAITING_APPROVAL, msg.STATUS_WAITING_APPROVAL),
            (Config.RequestStatus.IN_REPAIR, msg.STATUS_IN_REPAIR),
        ],
        Config.RequestStatus.WAITING_APPROVAL: [
            (Config.RequestStatus.IN_REPAIR, msg.STATUS_IN_REPAIR),
            (Config.RequestStatus.CANCELLED, msg.STATUS_CANCELLED),
        ],
        Config.RequestStatus.IN_REPAIR: [
            (Config.RequestStatus.READY, msg.STATUS_READY),
        ],
        Config.RequestStatus.READY: [
            (Config.RequestStatus.COMPLETED, msg.STATUS_COMPLETED),
        ],
    }
    
    keyboard = []
    
    if current_status in status_transitions:
        for new_status, status_text in status_transitions[current_status]:
            keyboard.append([InlineKeyboardButton(
                status_text,
                callback_data=f"set_status_{request_id}_{new_status}"
            )])
    
    keyboard.append([InlineKeyboardButton(msg.BTN_BACK, callback_data=f"view_request_{request_id}")])
    
    return InlineKeyboardMarkup(keyboard)


def get_price_list_menu_keyboard(lang='am'):
    """Клавиатура меню прайс-листа"""
    from bot.messages import get_messages
    msg = get_messages(lang)
    
    keyboard = [
        [InlineKeyboardButton(msg.BTN_VIEW, callback_data="price_list_view")],
        [InlineKeyboardButton(msg.BTN_ADD, callback_data="price_list_add")],
        [InlineKeyboardButton(msg.BTN_EDIT, callback_data="price_list_edit")],
        [InlineKeyboardButton(msg.BTN_DELETE, callback_data="price_list_delete")],
    ]
    return InlineKeyboardMarkup(keyboard)


def get_price_list_view_keyboard(price_items: List[Dict], lang='am'):
    """Клавиатура просмотра прайс-листа"""
    from bot.messages import get_messages
    msg = get_messages(lang)
    
    keyboard = []
    
    for i, item in enumerate(price_items):
        button_text = f"{item['service_name']} - {item['price_min']}-{item['price_max']} AMD"
        keyboard.append([InlineKeyboardButton(
            button_text, 
            callback_data=f"price_item_{i}"
        )])
    
    keyboard.append([InlineKeyboardButton(msg.BTN_BACK, callback_data="back_to_price_menu")])
    
    return InlineKeyboardMarkup(keyboard)


def get_accept_reject_keyboard(request_id: str, lang='am'):
    """Клавиатура принятия/отклонения заявки для СЦ"""
    from bot.messages import get_messages
    msg = get_messages(lang)
    
    keyboard = [
        [
            InlineKeyboardButton(msg.BTN_ACCEPT, callback_data=f"accept_{request_id}"),
            InlineKeyboardButton(msg.BTN_REJECT, callback_data=f"reject_{request_id}"),
        ],
        [InlineKeyboardButton(msg.BTN_VIEW, callback_data=f"view_request_{request_id}")]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_cancel_keyboard(lang='am'):
    """Простая клавиатура отмены"""
    from bot.messages import get_messages
    msg = get_messages(lang)
    
    keyboard = [[InlineKeyboardButton(msg.BTN_CANCEL, callback_data="cancel")]]
    return InlineKeyboardMarkup(keyboard)


def get_back_keyboard(callback_data: str, lang='am'):
    """Клавиатура с кнопкой назад"""
    from bot.messages import get_messages
    msg = get_messages(lang)
    
    keyboard = [[InlineKeyboardButton(msg.BTN_BACK, callback_data=callback_data)]]
    return InlineKeyboardMarkup(keyboard)


def get_chat_keyboard(request_id: str, lang='am'):
    """Клавиатура для чата"""
    from bot.messages import get_messages
    msg = get_messages(lang)
    
    keyboard = [
        [InlineKeyboardButton(msg.BTN_BACK, callback_data=f"view_request_{request_id}")]
    ]
    return InlineKeyboardMarkup(keyboard)


def _get_status_emoji(status: str) -> str:
    """Получить эмодзи для статуса"""
    status_emojis = {
        Config.RequestStatus.NEW: "🆕",
        Config.RequestStatus.ACCEPTED: "✅",
        Config.RequestStatus.DIAGNOSTICS: "🔍",
        Config.RequestStatus.WAITING_APPROVAL: "⏳",
        Config.RequestStatus.IN_REPAIR: "🔧",
        Config.RequestStatus.READY: "✨",
        Config.RequestStatus.COMPLETED: "🎉",
        Config.RequestStatus.CANCELLED: "❌",
        Config.RequestStatus.REJECTED: "🚫",
    }
    return status_emojis.get(status, "❓")


def format_request_button_text(request: Dict, lang='am') -> str:
    """Форматирование текста кнопки заявки"""
    status_emoji = _get_status_emoji(request['status'])
    
    # Сокращаем текст если слишком длинный
    brand = request['device_brand'][:15]
    model = request['device_model'][:15]
    
    return f"{status_emoji} {request['request_id']} - {brand} {model}"


def get_confirmation_keyboard(confirm_callback: str, cancel_callback: str, lang='am'):
    """Универсальная клавиатура подтверждения"""
    from bot.messages import get_messages
    msg = get_messages(lang)
    
    keyboard = [
        [
            InlineKeyboardButton(msg.BTN_CONFIRM, callback_data=confirm_callback),
            InlineKeyboardButton(msg.BTN_CANCEL, callback_data=cancel_callback),
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


# Вспомогательные функции для работы с callback_data

def parse_callback_data(callback_data: str) -> tuple:
    """
    Парсинг callback_data
    
    Args:
        callback_data: Строка callback_data
        
    Returns:
        (action, *params)
    """
    parts = callback_data.split('_', 1)
    if len(parts) == 1:
        return (parts[0],)
    return (parts[0], parts[1])


def create_callback_data(action: str, *params) -> str:
    """
    Создание callback_data
    
    Args:
        action: Действие
        *params: Параметры
        
    Returns:
        Строка callback_data
    """
    if not params:
        return action
    return f"{action}_{'_'.join(str(p) for p in params)}"


# Клавиатуры для административных функций

def get_admin_menu_keyboard(lang='am'):
    """Клавиатура админского меню"""
    keyboard = [
        [InlineKeyboardButton("📊 Статистика", callback_data="admin_stats")],
        [InlineKeyboardButton("👥 Пользователи", callback_data="admin_users")],
        [InlineKeyboardButton("🔧 Сервисные центры", callback_data="admin_sc")],
        [InlineKeyboardButton("📢 Рассылка", callback_data="admin_broadcast")],
    ]
    return InlineKeyboardMarkup(keyboard)


def get_service_center_approve_keyboard(sc_telegram_id: int, lang='am'):
    """Клавиатура одобрения СЦ"""
    keyboard = [
        [
            InlineKeyboardButton("✅ Одобрить", callback_data=f"approve_sc_{sc_telegram_id}"),
            InlineKeyboardButton("🚫 Отклонить", callback_data=f"reject_sc_{sc_telegram_id}"),
        ],
        [InlineKeyboardButton("◀️ Назад", callback_data="admin_sc")]
    ]
    return InlineKeyboardMarkup(keyboard)