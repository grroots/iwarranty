# bot/handlers/service_center_fsm.py
"""
FSM для сервисного центра
Обработка заявок и управление статусами
ИСПРАВЛЕНО: Правильная инициализация NotificationService с bot и db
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
from bot.keyboards import get_status_update_keyboard, get_back_keyboard
from bot.notifications import NotificationService

logger = logging.getLogger(__name__)

# Состояния FSM для обновления статуса
UPDATE_STATUS_SELECT, UPDATE_STATUS_COMMENT = range(2)

# Состояния FSM для управления прайс-листом
PRICE_SERVICE_NAME, PRICE_VALUE = range(2)


# ===============================================
# ПРИЕМ И ОТКЛОНЕНИЕ ЗАЯВОК
# ===============================================

async def accept_request(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    СЦ принимает заявку
    """
    # ✅ Получаем db из модуля database_instance
    db = database_instance.get_db()
    
    if not db:
        logger.error("База данных не инициализирована!")
        await update.message.reply_text("❌ Ошибка инициализации. Попробуйте позже.")
        return
    
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    user = db.get_user(user_id)
    
    if not user or user.get('role') != 'SERVICE_CENTER':
        await query.edit_message_text("❌ Доступ запрещен")
        return
    
    lang = user.get('language', Config.DEFAULT_LANGUAGE)
    msg = get_messages(lang)
    
    # Получаем ID заявки из callback_data
    request_id = query.data.replace('accept_', '')
    
    # Получаем информацию о СЦ
    sc_info = db.get_service_center(user_id)
    sc_id = sc_info.get('center_id')
    
    # Проверяем лимиты СЦ
    current_count = sc_info.get('current_month_count', 0)
    monthly_limit = sc_info.get('monthly_limit', 0)
    
    if current_count >= monthly_limit:
        await query.answer(
            f"⚠️ Достигнут месячный лимит заявок ({monthly_limit})",
            show_alert=True
        )
        return
    
    # Обновляем заявку
    success = db.update_request(
        request_id,
        service_center_telegram_id=user_id,
        center_id=sc_id,
        center_name=sc_info.get('name'),
        status='ACCEPTED',
        updated_at=datetime.now().isoformat()
    )
    
    if success:
        # Увеличиваем счетчик заявок СЦ
        db.increment_sc_request_count(sc_id)
        
        # ✅ НОВОЕ: Проверяем достижение 80% лимита для предупреждения
        updated_sc = db.get_service_center(center_id=sc_id)
        updated_count = int(updated_sc.get('current_month_count', 0))
        monthly_limit = int(sc_info.get('monthly_limit', 0))
        
        if monthly_limit > 0:
            usage_percent = (updated_count / monthly_limit) * 100
            
            # Предупреждение при 80%
            if usage_percent >= 80 and updated_count < monthly_limit:
                await notifier.notify_monthly_limit_warning(
                    user_id,
                    updated_count,
                    monthly_limit
                )
            
            # Уведомление при 100%
            if updated_count >= monthly_limit:
                await notifier.notify_monthly_limit_reached(
                    user_id,
                    monthly_limit
                )
        
        # Получаем данные заявки
        request = db.get_request(request_id)
        
        # ✅ ИСПРАВЛЕНО: Правильная инициализация NotificationService
        notifier = NotificationService(context.bot, db)
        client_id = request.get('client_telegram_id')
        
        # Уведомляем клиента об изменении статуса
        await notifier.notify_status_change(
            request_id,
            'ACCEPTED',
            client_id,
            f"Ваша заявка принята сервисным центром {sc_info.get('name')}"
        )
        
        await query.edit_message_text(
            f"✅ **Заявка принята**\n\n"
            f"📋 ID: {request_id}\n"
            f"👤 Клиент: {request.get('client_name')}\n"
            f"📞 Телефон: {request.get('client_phone')}\n\n"
            f"Клиент получил уведомление.\n"
            f"Используйте /active_requests для просмотра всех активных заявок.",
            parse_mode='Markdown'
        )
        
        logger.info(f"Request {request_id} accepted by SC {sc_id}")
    else:
        await query.edit_message_text("❌ Ошибка при обновлении заявки")


async def reject_request(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    СЦ отклоняет заявку с причиной
    """
    query = update.callback_query
    await query.answer()
    
    request_id = query.data.replace('reject_', '')
    
    # Сохраняем ID заявки для следующего шага
    context.user_data['rejecting_request'] = request_id
    
    await query.edit_message_text(
        "🚫 **Отклонение заявки**\n\n"
        "Пожалуйста, укажите причину отклонения.\n"
        "Это поможет клиенту понять, почему заявка не принята.\n\n"
        "Или отправьте /cancel для отмены.",
        parse_mode='Markdown'
    )


async def receive_rejection_reason(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Получение причины отклонения и обновление заявки
    """
    # ✅ Получаем db из модуля database_instance
    db = database_instance.get_db()
    
    if not db:
        logger.error("База данных не инициализирована!")
        await update.message.reply_text("❌ Ошибка инициализации. Попробуйте позже.")
        return
    
    user_id = update.effective_user.id
    user = db.get_user(user_id)
    
    if not user:
        return
    
    lang = user.get('language', Config.DEFAULT_LANGUAGE)
    msg = get_messages(lang)
    
    request_id = context.user_data.get('rejecting_request')
    reason = update.message.text
    
    if not request_id:
        await update.message.reply_text("❌ Ошибка: заявка не найдена")
        return
    
    # Обновляем заявку
    success = db.update_request(
        request_id,
        status='REJECTED',
        rejection_reason=reason,
        updated_at=datetime.now().isoformat()
    )
    
    if success:
        # Получаем данные заявки
        request = db.get_request(request_id)
        
        # ✅ ИСПРАВЛЕНО: Правильная инициализация NotificationService
        notifier = NotificationService(context.bot, db)
        client_id = request.get('client_telegram_id')
        
        # Уведомляем клиента об отклонении
        await notifier.notify_status_change(
            request_id,
            'REJECTED',
            client_id,
            f"Заявка отклонена. Причина: {reason}"
        )
        
        await update.message.reply_text(
            f"✅ **Заявка отклонена**\n\n"
            f"📋 ID: {request_id}\n"
            f"❌ Причина: {reason}\n\n"
            f"Клиент получил уведомление.",
            parse_mode='Markdown'
        )
        
        logger.info(f"Request {request_id} rejected by SC")
        
        # Очищаем данные
        context.user_data.pop('rejecting_request', None)
    else:
        await update.message.reply_text("❌ Ошибка при обновлении заявки")


# ===============================================
# FSM ОБНОВЛЕНИЯ СТАТУСА
# ===============================================

async def start_update_status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Начало процесса обновления статуса заявки
    """
    # ✅ Получаем db из модуля database_instance
    db = database_instance.get_db()
    
    if not db:
        logger.error("База данных не инициализирована!")
        await update.message.reply_text("❌ Ошибка инициализации. Попробуйте позже.")
        return
    
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    user = db.get_user(user_id)
    
    if not user:
        return ConversationHandler.END
    
    lang = user.get('language', Config.DEFAULT_LANGUAGE)
    msg = get_messages(lang)
    
    # Получаем ID заявки
    request_id = query.data.replace('update_status_', '')
    request = db.get_request(request_id)
    
    if not request:
        await query.edit_message_text("❌ Заявка не найдена")
        return ConversationHandler.END
    
    current_status = request.get('status')
    
    # Сохраняем данные в контекст
    context.user_data['updating_request'] = request_id
    context.user_data['current_status'] = current_status
    
    # Показываем доступные статусы
    keyboard = get_status_update_keyboard(request_id, current_status, lang)
    
    await query.edit_message_text(
        f"🔄 **Обновление статуса**\n\n"
        f"📋 Заявка: {request_id}\n"
        f"📱 Устройство: {request.get('product_name')}\n"
        f"📊 Текущий статус: **{current_status}**\n\n"
        f"Выберите новый статус:",
        reply_markup=keyboard,
        parse_mode='Markdown'
    )
    
    return UPDATE_STATUS_SELECT


async def receive_new_status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Получение нового статуса и запрос комментария
    """
    query = update.callback_query
    await query.answer()
    
    new_status = query.data.replace('set_status_', '')
    context.user_data['new_status'] = new_status
    
    # Запрашиваем комментарий
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("⏭️ Пропустить", callback_data='skip_comment')],
        [InlineKeyboardButton("❌ Отменить", callback_data='cancel_update')]
    ])
    
    await query.edit_message_text(
        f"💬 **Добавить комментарий?**\n\n"
        f"Новый статус: **{new_status}**\n\n"
        f"Вы можете добавить комментарий для клиента или пропустить этот шаг.",
        reply_markup=keyboard,
        parse_mode='Markdown'
    )
    
    return UPDATE_STATUS_COMMENT


async def receive_status_comment(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Получение комментария и обновление статуса
    """
    # ✅ Получаем db из модуля database_instance
    db = database_instance.get_db()
    
    if not db:
        logger.error("База данных не инициализирована!")
        await update.message.reply_text("❌ Ошибка инициализации. Попробуйте позже.")
        return
    
    user_id = update.effective_user.id
    user = db.get_user(user_id)
    
    lang = user.get('language', Config.DEFAULT_LANGUAGE)
    msg = get_messages(lang)
    
    request_id = context.user_data.get('updating_request')
    new_status = context.user_data.get('new_status')
    comment = update.message.text
    
    # Обновляем заявку
    success = db.update_request(
        request_id,
        status=new_status,
        comment=comment,
        updated_at=datetime.now().isoformat()
    )
    
    if success:
        # Получаем данные заявки
        request = db.get_request(request_id)
        
        # ✅ ИСПРАВЛЕНО: Правильная инициализация NotificationService
        notifier = NotificationService(context.bot, db)
        client_id = request.get('client_telegram_id')
        
        # Уведомляем клиента об изменении статуса
        await notifier.notify_status_change(
            request_id,
            new_status,
            client_id,
            comment
        )
        
        await update.message.reply_text(
            f"✅ **Статус обновлен**\n\n"
            f"📋 Заявка: {request_id}\n"
            f"📊 Новый статус: **{new_status}**\n"
            f"💬 Комментарий: {comment}\n\n"
            f"Клиент получил уведомление.",
            parse_mode='Markdown'
        )
        
        logger.info(f"Status updated for request {request_id}: {new_status}")
        
        # Очищаем данные
        context.user_data.clear()
        return ConversationHandler.END
    else:
        await update.message.reply_text("❌ Ошибка при обновлении статуса")
        return ConversationHandler.END


async def skip_status_comment(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Пропуск комментария при обновлении статуса
    """
    # ✅ Получаем db из модуля database_instance
    db = database_instance.get_db()
    
    if not db:
        logger.error("База данных не инициализирована!")
        await update.message.reply_text("❌ Ошибка инициализации. Попробуйте позже.")
        return
    
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    user = db.get_user(user_id)
    
    lang = user.get('language', Config.DEFAULT_LANGUAGE)
    
    request_id = context.user_data.get('updating_request')
    new_status = context.user_data.get('new_status')
    
    # Обновляем без комментария
    success = db.update_request(
        request_id,
        status=new_status,
        updated_at=datetime.now().isoformat()
    )
    
    if success:
        # Получаем данные заявки
        request = db.get_request(request_id)
        
        # ✅ ИСПРАВЛЕНО: Правильная инициализация NotificationService
        notifier = NotificationService(context.bot, db)
        client_id = request.get('client_telegram_id')
        
        # Уведомляем клиента об изменении статуса
        await notifier.notify_status_change(
            request_id,
            new_status,
            client_id
        )
        
        await query.edit_message_text(
            f"✅ **Статус обновлен**\n\n"
            f"📋 Заявка: {request_id}\n"
            f"📊 Новый статус: **{new_status}**\n\n"
            f"Клиент получил уведомление.",
            parse_mode='Markdown'
        )
        
        logger.info(f"Status updated for request {request_id}: {new_status}")
        
        # Очищаем данные
        context.user_data.clear()
        return ConversationHandler.END
    else:
        await query.edit_message_text("❌ Ошибка при обновлении статуса")
        return ConversationHandler.END


async def cancel_status_update(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Отмена обновления статуса
    """
    query = update.callback_query
    await query.answer()
    
    await query.edit_message_text(
        "🚫 Обновление статуса отменено"
    )
    
    context.user_data.clear()
    return ConversationHandler.END


def get_update_status_handler() -> ConversationHandler:
    """
    Создает и возвращает ConversationHandler для обновления статуса
    """
    return ConversationHandler(
        entry_points=[
            CallbackQueryHandler(start_update_status, pattern=r'^update_status_')
        ],
        states={
            UPDATE_STATUS_SELECT: [
                CallbackQueryHandler(receive_new_status, pattern=r'^set_status_')
            ],
            UPDATE_STATUS_COMMENT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_status_comment),
                CallbackQueryHandler(skip_status_comment, pattern=r'^skip_comment$'),
                CallbackQueryHandler(cancel_status_update, pattern=r'^cancel_update$')
            ]
        },
        fallbacks=[
            CommandHandler('cancel', cancel_status_update),
            CallbackQueryHandler(cancel_status_update, pattern=r'^cancel$')
        ],
        name='update_status_conversation',
        persistent=False
    )


# ===============================================
# ПРОСМОТР ДЕТАЛЕЙ ЗАЯВКИ
# ===============================================

async def view_request_details(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Показать детали заявки с кнопками действий
    """
    # ✅ Получаем db из модуля database_instance
    db = database_instance.get_db()
    
    if not db:
        logger.error("База данных не инициализирована!")
        await update.message.reply_text("❌ Ошибка инициализации. Попробуйте позже.")
        return
    
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    user = db.get_user(user_id)
    
    if not user:
        return
    
    lang = user.get('language', Config.DEFAULT_LANGUAGE)
    msg = get_messages(lang)
    
    # Получаем ID заявки
    request_id = query.data.replace('view_request_', '')
    request = db.get_request(request_id)
    
    if not request:
        await query.edit_message_text("❌ Заявка не найдена")
        return
    
    # Формируем детальное сообщение
    details = f"📋 **Заявка {request_id}**\n\n"
    
    details += f"👤 **Клиент:**\n"
    details += f"   • Имя: {request.get('client_name')}\n"
    details += f"   • Телефон: {request.get('client_phone')}\n\n"
    
    details += f"📱 **Устройство:**\n"
    details += f"   • {request.get('product_name')}\n"
    details += f"   • Тип: {request.get('product_type')}\n"
    details += f"   • Бренд: {request.get('product_brand')}\n"
    details += f"   • Модель: {request.get('product_model')}\n\n"
    
    details += f"📝 **Проблема:**\n{request.get('description')}\n\n"
    
    details += f"📍 Район: {request.get('district')}\n"
    details += f"📊 Статус: **{request.get('status')}**\n"
    details += f"📅 Создана: {request.get('created_at')}\n"
    
    # Кнопки действий
    buttons = []
    
    current_status = request.get('status')
    
    if current_status == 'NEW':
        buttons.append([
            InlineKeyboardButton("✅ Принять", callback_data=f'accept_{request_id}'),
            InlineKeyboardButton("❌ Отклонить", callback_data=f'reject_{request_id}')
        ])
    elif current_status in ['ACCEPTED', 'IN_PROGRESS']:
        buttons.append([
            InlineKeyboardButton("🔄 Изменить статус", callback_data=f'update_status_{request_id}')
        ])
    
    buttons.append([
        InlineKeyboardButton("💬 Открыть чат", callback_data=f'chat_start_{request_id}')
    ])
    buttons.append([
        InlineKeyboardButton("🔙 Назад", callback_data='back_to_requests')
    ])
    
    keyboard = InlineKeyboardMarkup(buttons)
    
    await query.edit_message_text(
        details,
        reply_markup=keyboard,
        parse_mode='Markdown'
    )
    
    # Если есть фото, отправляем их
    photos = []
    for i in range(1, 4):
        photo_id = request.get(f'photo_file_id_{i}')
        if photo_id:
            photos.append(photo_id)
    
    if photos:
        await query.message.reply_text("📸 Фото устройства:")
        for photo_id in photos:
            try:
                await context.bot.send_photo(
                    chat_id=query.message.chat_id,
                    photo=photo_id
                )
            except Exception as e:
                logger.error(f"Error sending photo: {e}")
