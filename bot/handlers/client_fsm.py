# bot/handlers/client_fsm.py
"""
FSM для создания заявки клиентом
Полная реализация всех 8 шагов процесса создания заявки
ИСПРАВЛЕНО: Правильная инициализация NotificationService с bot и db
✅ ИСПРАВЛЕНО: Заменены все msg['key'] на msg.CONSTANT для корректной работы с модулями сообщений
"""

import logging
from datetime import datetime
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import (
    ContextTypes,
    ConversationHandler,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters
)

from bot import database_instance
from bot.messages import get_messages
from bot.config import Config
from bot.keyboards import (
    get_device_type_keyboard,
    get_district_keyboard,
    get_back_keyboard,
    get_request_confirm_keyboard
)
from bot.validators import (
    validate_product_name,
    validate_description,
    sanitize_text
)
from bot.notifications import NotificationService

logger = logging.getLogger(__name__)

# Состояния FSM
(
    DEVICE_TYPE,
    DEVICE_BRAND,
    DEVICE_MODEL,
    PROBLEM_DESCRIPTION,
    PHOTOS,
    DISTRICT,
    SELECT_SC,
    CONFIRM
) = range(8)

FIND_DISTRICT = 100
FIND_VIEW_SC = 101

async def start_request(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Начало создания заявки - выбор типа устройства
    """
    db = database_instance.get_db()
    if not db:
        logger.error("База данных не инициализирована!")
        await update.message.reply_text("❌ Ошибка инициализации")
        return ConversationHandler.END
    
    user_id = update.effective_user.id
    lang = context.user_data.get('language', 'am')
    msg = get_messages(lang)
    
    # Инициализируем данные заявки
    context.user_data['request_data'] = {}
    
    logger.info(f"User {user_id} started creating new request")
    
    # Отправляем клавиатуру выбора типа устройства
    keyboard = get_device_type_keyboard(lang)
    await update.message.reply_text(
        msg.REQUEST_DEVICE_TYPE,
        reply_markup=keyboard
    )
    
    return DEVICE_TYPE


async def device_type_selected(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Обработка выбора типа устройства
    """
    query = update.callback_query
    await query.answer()
    
    device_type = query.data.replace('device_', '')
    context.user_data['request_data']['device_type'] = device_type
    
    lang = context.user_data.get('language', 'am')
    msg = get_messages(lang)
    
    logger.info(f"Selected device type: {device_type}")
    
    # Запрашиваем бренд
    await query.edit_message_text(
        msg.REQUEST_DEVICE_BRAND
    )
    
    return DEVICE_BRAND


async def device_brand_entered(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Обработка ввода бренда устройства
    """
    brand = sanitize_text(update.message.text)
    
    if not validate_product_name(brand):
        lang = context.user_data.get('language', 'am')
        msg = get_messages(lang)
        await update.message.reply_text(msg.BRAND_INVALID)
        return DEVICE_BRAND
    
    context.user_data['request_data']['device_brand'] = brand
    
    lang = context.user_data.get('language', 'am')
    msg = get_messages(lang)
    
    logger.info(f"Brand entered: {brand}")
    
    # Запрашиваем модель
    await update.message.reply_text(msg.REQUEST_DEVICE_MODEL)
    
    return DEVICE_MODEL


async def device_model_entered(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Обработка ввода модели устройства
    """
    model = sanitize_text(update.message.text)
    
    if not validate_product_name(model):
        lang = context.user_data.get('language', 'am')
        msg = get_messages(lang)
        await update.message.reply_text(msg.MODEL_INVALID)
        return DEVICE_MODEL
    
    context.user_data['request_data']['device_model'] = model
    
    lang = context.user_data.get('language', 'am')
    msg = get_messages(lang)
    
    logger.info(f"Model entered: {model}")
    
    # Запрашиваем описание проблемы
    await update.message.reply_text(msg.REQUEST_PROBLEM_DESCRIPTION)
    
    return PROBLEM_DESCRIPTION


async def problem_description_entered(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Обработка ввода описания проблемы
    """
    description = sanitize_text(update.message.text)
    
    if not validate_description(description):
        lang = context.user_data.get('language', 'am')
        msg = get_messages(lang)
        await update.message.reply_text(msg.DESCRIPTION_INVALID)
        return PROBLEM_DESCRIPTION
    
    context.user_data['request_data']['description'] = description
    
    lang = context.user_data.get('language', 'am')
    msg = get_messages(lang)
    
    logger.info(f"Description entered: {description[:50]}...")
    
    # Запрашиваем фото (можно пропустить)
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(msg.BTN_SKIP_PHOTOS, callback_data='skip_photos')]
    ])
    
    await update.message.reply_text(
        msg.REQUEST_PHOTOS,
        reply_markup=keyboard
    )
    
    return PHOTOS


async def photo_received(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Обработка получения фото
    """
    if 'photos' not in context.user_data['request_data']:
        context.user_data['request_data']['photos'] = []
    
    photo = update.message.photo[-1]  # Берем наибольшее разрешение
    context.user_data['request_data']['photos'].append(photo.file_id)
    
    lang = context.user_data.get('language', 'am')
    msg = get_messages(lang)
    
    photos_count = len(context.user_data['request_data']['photos'])
    
    if photos_count < 3:
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton(msg.BTN_DONE_PHOTOS, callback_data='skip_photos')]
        ])
        await update.message.reply_text(
            msg.PHOTO_RECEIVED.format(count=photos_count),
            reply_markup=keyboard
        )
        return PHOTOS
    else:
        # Максимум 3 фото
        return await skip_photos(update, context)


async def skip_photos(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Пропуск загрузки фото или завершение загрузки
    """
    if update.callback_query:
        query = update.callback_query
        await query.answer()
    
    lang = context.user_data.get('language', 'am')
    msg = get_messages(lang)
    
    # Переходим к выбору района
    db = database_instance.get_db()
    keyboard = get_district_keyboard(lang, db)
    
    if update.callback_query:
        await query.edit_message_text(
            msg.REQUEST_DISTRICT,
            reply_markup=keyboard
        )
    else:
        await update.message.reply_text(
            msg.REQUEST_DISTRICT,
            reply_markup=keyboard
        )
    
    return DISTRICT


async def district_selected(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Обработка выбора района
    """
    logger.info("🔥 DISTRICT_SELECTED ВЫЗВАНА!")
    logger.info(f"Callback data: {update.callback_query.data if update.callback_query else 'NO QUERY'}")
    
    db = database_instance.get_db()
    if not db:
        logger.error("База данных не инициализирована!")
        await update.callback_query.answer("❌ Ошибка инициализации")
        return ConversationHandler.END
    
    query = update.callback_query
    await query.answer()
    
    district = query.data.replace('district_', '')
    context.user_data['request_data']['district'] = district
    
    lang = context.user_data.get('language', 'am')
    msg = get_messages(lang)
    
    logger.info(f"District selected: {district}")
    
    # Получаем список СЦ в выбранном районе
    service_centers = db.get_service_centers_by_district(district)
    
    if not service_centers:
        await query.edit_message_text(
            msg.NO_SERVICE_CENTERS
        )
        return ConversationHandler.END
    
    # Формируем клавиатуру с СЦ
    buttons = []
    for sc in service_centers:
        button_text = f"🏢 {sc['name']}\n📞 {sc['phone']}\n📍 {sc['address']}"
        buttons.append([InlineKeyboardButton(
            button_text,
            callback_data=f"sc_{sc['center_id']}"
        )])
    
    keyboard = InlineKeyboardMarkup(buttons)
    
    await query.edit_message_text(
        msg.REQUEST_SELECT_SERVICE_CENTER,
        reply_markup=keyboard
    )
    
    return SELECT_SC


async def service_center_selected(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Обработка выбора сервисного центра
    """
    db = database_instance.get_db()
    if not db:
        logger.error("База данных не инициализирована!")
        await update.callback_query.answer("❌ Ошибка инициализации")
        return ConversationHandler.END
    
    query = update.callback_query
    await query.answer()
    
    sc_id = query.data.replace('sc_', '')
    context.user_data['request_data']['service_center_id'] = sc_id
    
    # Получаем информацию о СЦ
    sc_info = db.get_service_center(sc_id)
    if sc_info:
        context.user_data['request_data']['service_center_name'] = sc_info['name']
    
    lang = context.user_data.get('language', 'am')
    msg = get_messages(lang)
    
    logger.info(f"Service center selected: {sc_id}")
    
    # Показываем сводку для подтверждения
    request_data = context.user_data['request_data']
    
    summary = msg.REQUEST_SUMMARY.format(
        device_type=request_data['device_type'],
        brand=request_data['device_brand'],
        model=request_data['device_model'],
        description=request_data['description'],
        district=request_data['district'],
        sc_name=sc_info['name'],
        sc_phone=sc_info['phone'],
        sc_address=sc_info['address']
    )
    
    # ✅ ИСПРАВЛЕНО: Используем правильную функцию с правильной сигнатурой
    keyboard = get_request_confirm_keyboard(lang)
    
    await query.edit_message_text(
        summary,
        reply_markup=keyboard
    )
    
    return CONFIRM


async def confirm_request(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Подтверждение и создание заявки
    """
    # ✅ Получаем db из модуля database_instance
    db = database_instance.get_db()
    
    if not db:
        logger.error("База данных не инициализирована!")
        await update.callback_query.answer("❌ Ошибка инициализации")
        return ConversationHandler.END
    
    query = update.callback_query
    await query.answer()
    
    # ✅ ИСПРАВЛЕНО: Правильная обработка callback_data
    action = query.data  # Не используем replace, т.к. callback_data уже правильные
    lang = context.user_data.get('language', 'am')
    msg = get_messages(lang)
    
    # ✅ ИСПРАВЛЕНО: Проверяем правильные значения callback_data
    if action == 'confirm_request':
        # Создаем заявку
        user_id = query.from_user.id
        user = db.get_user(user_id)
        request_data = context.user_data['request_data']
        
        photos = request_data.get('photos', [])

        # Подготовка данных для БД
        new_request = {
            'client_telegram_id': user_id,
            'client_name': user.get('name'),
            'client_phone': user.get('phone'),
            'product_name': f"{request_data['device_brand']} {request_data['device_model']}",
            'product_type': request_data['device_type'],
            'product_brand': request_data['device_brand'],
            'product_model': request_data['device_model'],
            'district': request_data['district'],
            'center_id': request_data['service_center_id'],
            'center_name': request_data['service_center_name'],
            'description': request_data['description'],
            'photo_file_id_1': photos[0] if len(photos) > 0 else None,
            'photo_file_id_2': photos[1] if len(photos) > 1 else None,
            'photo_file_id_3': photos[2] if len(photos) > 2 else None,
            'status': 'NEW',
            'created_at': datetime.now().isoformat()
        }
        
        # Создаем заявку в БД
        request_id = db.create_request(new_request)
        
        if request_id:
            logger.info(f"Request created: {request_id}")
            
            # ✅ ИСПРАВЛЕНО: Передаем bot и db в NotificationService
            notifier = NotificationService(context.bot, db)
            sc_info = db.get_service_center(request_data['service_center_id'])
            sc_telegram_id = sc_info.get('telegram_id')
            
            if sc_telegram_id:
                # Отправляем уведомление СЦ (передаем только request_id и telegram_id)
                await notifier.notify_new_request(request_id, sc_telegram_id)
            
            # Успешное сообщение клиенту
            await query.edit_message_text(
                msg.REQUEST_CREATED.format(request_id=request_id)
            )
            
            # Очищаем данные
            context.user_data.pop('request_data', None)
            
            return ConversationHandler.END
        else:
            await query.edit_message_text(msg.REQUEST_CREATE_ERROR)
            return ConversationHandler.END
    
    elif action == 'request_cancel':
        # Отмена создания заявки
        await query.edit_message_text(msg.REQUEST_CANCELLED)
        context.user_data.pop('request_data', None)
        return ConversationHandler.END
    
    return ConversationHandler.END


async def cancel_request(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Отмена создания заявки
    """
    lang = context.user_data.get('language', 'am')
    msg = get_messages(lang)
    
    await update.message.reply_text(msg.REQUEST_CANCELLED)
    context.user_data.pop('request_data', None)
    
    return ConversationHandler.END

async def find_service_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Команда поиска сервисного центра - начало
    Показывает список районов
    """
    db = database_instance.get_db()
    
    if not db:
        logger.error("База данных не инициализирована!")
        await update.message.reply_text("❌ Ошибка инициализации. Попробуйте позже.")
        return ConversationHandler.END
    
    user_id = update.effective_user.id
    user = db.get_user(user_id)
    
    if not user:
        await update.message.reply_text("❌ Вы не зарегистрированы. Нажмите /start")
        return ConversationHandler.END
    
    lang = user.get('language', Config.DEFAULT_LANGUAGE)
    context.user_data['language'] = lang
    msg = get_messages(lang)
    
    # Получаем список районов из БД
    districts = db.get_all_districts()
    
    if not districts:
        await update.message.reply_text(msg.NO_DISTRICTS_AVAILABLE)
        return ConversationHandler.END
    
    # Создаем клавиатуру с районами
    keyboard = _create_districts_keyboard(districts, lang)
    
    await update.message.reply_text(
        msg.SELECT_DISTRICT_FOR_SEARCH,
        reply_markup=keyboard
    )
    
    return FIND_DISTRICT


async def find_district_selected(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Обработка выбора района - показываем список СЦ в районе
    """
    db = database_instance.get_db()
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    user = db.get_user(user_id)
    lang = context.user_data.get('language', Config.DEFAULT_LANGUAGE)
    msg = get_messages(lang)
    
    # Извлекаем district_id из callback_data
    district_id = query.data.replace('find_district_', '')
    
    # Сохраняем выбранный район в context
    context.user_data['selected_district'] = district_id
    
    # Получаем СЦ в этом районе (только активные и утвержденные)
    service_centers = db.get_service_centers_by_district(district_id, approved_only=True)
    
    if not service_centers:
        keyboard = [[InlineKeyboardButton(msg.BTN_BACK, callback_data="back_to_find_districts")]]
        await query.edit_message_text(
            msg.NO_SERVICE_CENTERS_IN_DISTRICT.format(district=district_id),
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return FIND_DISTRICT
    
    # Создаем клавиатуру со списком СЦ
    keyboard = _create_service_centers_keyboard(service_centers, lang)
    
    await query.edit_message_text(
        msg.SERVICE_CENTERS_LIST.format(
            district=district_id,
            count=len(service_centers)
        ),
        reply_markup=keyboard
    )
    
    return FIND_VIEW_SC


async def find_view_center_details(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Показать детальную информацию о выбранном СЦ
    """
    db = database_instance.get_db()
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    user = db.get_user(user_id)
    lang = context.user_data.get('language', Config.DEFAULT_LANGUAGE)
    msg = get_messages(lang)
    
    # Извлекаем center_id из callback_data
    center_id = query.data.replace('view_sc_', '')
    
    # Получаем полную информацию о СЦ
    sc = db.get_service_center(center_id=center_id)
    
    if not sc:
        await query.edit_message_text(msg.SERVICE_CENTER_NOT_FOUND)
        return ConversationHandler.END
    
    # Формируем детальное сообщение
    details = msg.SERVICE_CENTER_DETAILS.format(
        name=sc['name'],
        address=sc.get('address', msg.NOT_SPECIFIED),
        phone=sc.get('phone', msg.NOT_SPECIFIED),
        working_hours=sc.get('working_hours', msg.NOT_SPECIFIED),
        specializations=sc.get('specializations', msg.NOT_SPECIFIED),
        monthly_limit=sc.get('monthly_limit', '—'),
        current_count=sc.get('current_month_count', 0)
    )
    
    # Создаем клавиатуру с действиями
    keyboard = [
        [InlineKeyboardButton(msg.BTN_VIEW_PRICE_LIST, callback_data=f"prices_{center_id}")],
        [InlineKeyboardButton(msg.BTN_CREATE_REQUEST_TO_SC, callback_data=f"create_to_{center_id}")],
        [InlineKeyboardButton(msg.BTN_BACK_TO_LIST, callback_data=f"back_to_sc_list")],
        [InlineKeyboardButton(msg.BTN_CANCEL, callback_data="cancel_find_service")]
    ]
    
    await query.edit_message_text(
        details,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='Markdown'
    )
    
    return FIND_VIEW_SC


async def find_view_price_list(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Показать прайс-лист СЦ
    ИСПРАВЛЕНО: Использует telegram_id вместо center_id
    """
    db = database_instance.get_db()
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    user = db.get_user(user_id)
    lang = context.user_data.get('language', Config.DEFAULT_LANGUAGE)
    msg = get_messages(lang)
    
    # Извлекаем center_id из callback_data
    center_id = query.data.replace('prices_', '')
    
    # Получаем информацию о СЦ чтобы получить telegram_id
    sc = db.get_service_center(center_id=center_id)
    
    if not sc:
        await query.edit_message_text(msg.SERVICE_CENTER_NOT_FOUND)
        return ConversationHandler.END
    
    # Получаем прайс-лист по telegram_id
    prices = db.get_price_list(sc['telegram_id'])
    
    if not prices:
        message = msg.PRICE_LIST_NOT_AVAILABLE
    else:
        message = msg.PRICE_LIST_HEADER.format(center_id=center_id) + "\n\n"
        for price in prices:
            message += f"• {price['service_name']}: {price['price_min']}-{price['price_max']} {price['currency']}\n"
    
    keyboard = [
        [InlineKeyboardButton(msg.BTN_BACK, callback_data=f"view_sc_{center_id}")],
        [InlineKeyboardButton(msg.BTN_CANCEL, callback_data="cancel_find_service")]
    ]
    
    await query.edit_message_text(
        message,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    
    return FIND_VIEW_SC


async def find_create_request_to_sc(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Начать создание заявки в выбранный СЦ
    Переход в основной FSM создания заявки с предвыбранным СЦ
    """
    query = update.callback_query
    await query.answer()
    
    db = database_instance.get_db()
    user_id = update.effective_user.id
    user = db.get_user(user_id)
    lang = context.user_data.get('language', Config.DEFAULT_LANGUAGE)
    msg = get_messages(lang)
    
    center_id = query.data.replace('create_to_', '')
    
    # Сохраняем выбранный СЦ для основного FSM
    context.user_data['preselected_sc'] = center_id
    
    # Инициализируем данные заявки
    context.user_data['request_data'] = {}
    
    await query.edit_message_text(msg.REDIRECTING_TO_CREATE_REQUEST)
    
    # Запускаем основной FSM создания заявки (переходим к выбору типа устройства)
    keyboard = get_device_type_keyboard(lang)
    await query.message.reply_text(
        msg.REQUEST_DEVICE_TYPE,
        reply_markup=keyboard
    )
    
    return DEVICE_TYPE  # Переход в основной FSM!


async def find_back_to_sc_list(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Вернуться к списку СЦ в выбранном районе
    """
    db = database_instance.get_db()
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    user = db.get_user(user_id)
    lang = context.user_data.get('language', Config.DEFAULT_LANGUAGE)
    msg = get_messages(lang)
    
    # Получаем сохраненный район
    district_id = context.user_data.get('selected_district')
    
    if not district_id:
        await query.edit_message_text(msg.SESSION_EXPIRED)
        return ConversationHandler.END
    
    # Получаем список СЦ снова
    service_centers = db.get_service_centers_by_district(district_id, approved_only=True)
    
    keyboard = _create_service_centers_keyboard(service_centers, lang)
    
    await query.edit_message_text(
        msg.SERVICE_CENTERS_LIST.format(
            district=district_id,
            count=len(service_centers)
        ),
        reply_markup=keyboard
    )
    
    return FIND_VIEW_SC


async def find_back_to_districts(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Вернуться к выбору района
    """
    db = database_instance.get_db()
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    user = db.get_user(user_id)
    lang = context.user_data.get('language', Config.DEFAULT_LANGUAGE)
    msg = get_messages(lang)
    
    districts = db.get_all_districts()
    keyboard = _create_districts_keyboard(districts, lang)
    
    await query.edit_message_text(
        msg.SELECT_DISTRICT_FOR_SEARCH,
        reply_markup=keyboard
    )
    
    return FIND_DISTRICT


async def find_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Отменить поиск СЦ
    """
    query = update.callback_query
    await query.answer()
    
    db = database_instance.get_db()
    user_id = update.effective_user.id
    user = db.get_user(user_id)
    lang = context.user_data.get('language', Config.DEFAULT_LANGUAGE)
    msg = get_messages(lang)
    
    await query.edit_message_text(msg.SEARCH_CANCELLED)
    
    # Очищаем данные
    context.user_data.pop('selected_district', None)
    context.user_data.pop('preselected_sc', None)
    
    return ConversationHandler.END


# ==================== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ====================

def _create_districts_keyboard(districts: list, lang: str):
    """Создать клавиатуру с районами"""
    msg = get_messages(lang)
    
    keyboard = []
    
    # Группируем по 2 кнопки в ряд
    for i in range(0, len(districts), 2):
        row = []
        for j in range(2):
            if i + j < len(districts):
                district = districts[i + j]
                row.append(InlineKeyboardButton(
                    district['name_' + lang],
                    callback_data=f"find_district_{district['district_id']}"
                ))
        keyboard.append(row)
    
    keyboard.append([InlineKeyboardButton(msg.BTN_CANCEL, callback_data="cancel_find_service")])
    
    return InlineKeyboardMarkup(keyboard)


def _create_service_centers_keyboard(service_centers: list, lang: str):
    """Создать клавиатуру со списком СЦ"""
    msg = get_messages(lang)
    
    keyboard = []
    
    for sc in service_centers:
        button_text = f"🔧 {sc['name']}"
        keyboard.append([InlineKeyboardButton(
            button_text,
            callback_data=f"view_sc_{sc['center_id']}"
        )])
    
    keyboard.append([InlineKeyboardButton(msg.BTN_BACK, callback_data="back_to_find_districts")])
    keyboard.append([InlineKeyboardButton(msg.BTN_CANCEL, callback_data="cancel_find_service")])
    
    return InlineKeyboardMarkup(keyboard)

def get_client_conversation_handler() -> ConversationHandler:
    """
    Возвращает ConversationHandler для клиентского FSM
    ОБНОВЛЕНО: Добавлен функционал /find_service
    """
    return ConversationHandler(
        entry_points=[
            CommandHandler('new_request', start_request),
            CallbackQueryHandler(start_request, pattern='^new_request$'),
            # ✅ НОВОЕ: Добавили entry point для find_service
            CommandHandler('find_service', find_service_start),
        ],
        states={
            DEVICE_TYPE: [
                CallbackQueryHandler(device_type_selected, pattern='^device_')
            ],
            DEVICE_BRAND: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, device_brand_entered)
            ],
            DEVICE_MODEL: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, device_model_entered)
            ],
            PROBLEM_DESCRIPTION: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, problem_description_entered)
            ],
            PHOTOS: [
                MessageHandler(filters.PHOTO, photo_received),
                CallbackQueryHandler(skip_photos, pattern='^skip_photos$')
            ],
            DISTRICT: [
                CallbackQueryHandler(district_selected, pattern='^district_')
            ],
            SELECT_SC: [
                CallbackQueryHandler(service_center_selected, pattern='^sc_')
            ],
            CONFIRM: [
                CallbackQueryHandler(confirm_request, pattern='^(confirm_request|request_cancel)$')
            ],
            # ✅ НОВОЕ: Состояния для find_service
            FIND_DISTRICT: [
                CallbackQueryHandler(find_district_selected, pattern='^find_district_'),
                CallbackQueryHandler(find_cancel, pattern='^cancel_find_service$'),
            ],
            FIND_VIEW_SC: [
                CallbackQueryHandler(find_view_center_details, pattern='^view_sc_'),
                CallbackQueryHandler(find_view_price_list, pattern='^prices_'),
                CallbackQueryHandler(find_create_request_to_sc, pattern='^create_to_'),
                CallbackQueryHandler(find_back_to_sc_list, pattern='^back_to_sc_list$'),
                CallbackQueryHandler(find_back_to_districts, pattern='^back_to_find_districts$'),
                CallbackQueryHandler(find_cancel, pattern='^cancel_find_service$'),
            ],
        },
        fallbacks=[
            CommandHandler('cancel', cancel_request),
            CallbackQueryHandler(cancel_request, pattern='^cancel_request$'),
            # ✅ НОВОЕ: Fallback для find_service
            CallbackQueryHandler(find_cancel, pattern='^cancel_find_service$'),
        ],
        name="client_request_conversation",
        persistent=False,
        allow_reentry=True
    )