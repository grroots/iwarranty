# bot/handlers/chat.py
"""
Обработчик чата между клиентом и сервисным центром
✅ ИСПРАВЛЕНО: Удален неиспользуемый импорт GoogleSheetsDB
"""

import logging
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes, ConversationHandler, CommandHandler, MessageHandler, CallbackQueryHandler, filters

from bot import database_instance
from bot.keyboards import get_chat_keyboard, get_back_keyboard
from bot.messages import get_messages

logger = logging.getLogger(__name__)

# Состояния для чата
CHAT_MESSAGING = 1


async def start_chat(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Начать чат с СЦ по заявке"""
    # ✅ Получаем db из модуля database_instance
    db = database_instance.get_db()
    
    if not db:
        logger.error("База данных не инициализирована!")
        await update.message.reply_text("❌ Ошибка инициализации. Попробуйте позже.")
        return
    
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    user_lang = context.user_data.get('language', 'am')
    msg = get_messages(user_lang)
    
    # Получаем request_id из callback_data
    request_id = query.data.split('_')[-1]
    context.user_data['active_chat_request'] = request_id
    
    # Получаем информацию о заявке
    request_data = db.get_request(request_id)
    
    if not request_data:
        await query.edit_message_text(msg.REQUEST_NOT_FOUND)
        return ConversationHandler.END
    
    # Проверяем, что пользователь - клиент или СЦ этой заявки
    is_client = str(user_id) == str(request_data.get('client_telegram_id'))
    is_service_center = str(user_id) == str(request_data.get('service_center_telegram_id'))
    
    if not (is_client or is_service_center):
        await query.edit_message_text(msg.NO_CHAT_ACCESS)
        return ConversationHandler.END
    
    # Формируем сообщение о начале чата
    chat_partner = "Сервисный центр" if is_client else "Клиент"
    
    message = f"💬 {msg.CHAT_STARTED}\n\n"
    message += f"📋 {msg.REQUEST_ID}: {request_id}\n"
    message += f"👤 {msg.CHAT_WITH}: {chat_partner}\n\n"
    message += msg.CHAT_INSTRUCTION
    
    keyboard = get_back_keyboard('back_to_requests', user_lang)
    
    await query.edit_message_text(
        message,
        reply_markup=keyboard
    )
    
    return CHAT_MESSAGING


async def handle_chat_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Обработка сообщений в чате"""
    # ✅ Получаем db из модуля database_instance
    db = database_instance.get_db()
    
    if not db:
        logger.error("База данных не инициализирована!")
        await update.message.reply_text("❌ Ошибка инициализации. Попробуйте позже.")
        return
    
    user_id = update.effective_user.id
    user_lang = context.user_data.get('language', 'am')
    msg = get_messages(user_lang)
    
    request_id = context.user_data.get('active_chat_request')
    
    if not request_id:
        await update.message.reply_text(msg.NO_ACTIVE_CHAT)
        return ConversationHandler.END
    
    # Получаем данные заявки
    request_data = db.get_request(request_id)
    
    if not request_data:
        await update.message.reply_text(msg.REQUEST_NOT_FOUND)
        return ConversationHandler.END
    
    # Определяем отправителя и получателя
    is_client = str(user_id) == str(request_data.get('client_telegram_id'))
    
    sender_name = update.effective_user.first_name
    sender_type = "👤 Клиент" if is_client else "🏢 СЦ"
    
    # ID получателя
    recipient_id = (
        request_data.get('service_center_telegram_id') 
        if is_client 
        else request_data.get('client_telegram_id')
    )
    
    # Формируем сообщение для получателя
    message_text = update.message.text
    forward_message = f"{sender_type} ({sender_name}):\n{message_text}"
    
    # Сохраняем сообщение в историю чата
    db.save_message(request_id, user_id, sender_type, message_text)
    
    # Отправляем сообщение получателю
    try:
        await context.bot.send_message(
            chat_id=recipient_id,
            text=f"💬 {msg.NEW_MESSAGE} #{request_id}\n\n{forward_message}",
            reply_markup=get_chat_keyboard(user_lang, request_id)
        )
        
        # Подтверждение отправителю
        await update.message.reply_text(f"✅ {msg.MESSAGE_SENT}")
        
    except Exception as e:
        logger.error(f"Error sending chat message: {e}")
        await update.message.reply_text(msg.MESSAGE_SEND_ERROR)
    
    return CHAT_MESSAGING


async def view_chat_history(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Просмотр истории чата"""
    # ✅ Получаем db из модуля database_instance
    db = database_instance.get_db()
    
    if not db:
        logger.error("База данных не инициализирована!")
        await update.message.reply_text("❌ Ошибка инициализации. Попробуйте позже.")
        return
    
    query = update.callback_query
    await query.answer()
    
    user_lang = context.user_data.get('language', 'am')
    msg = get_messages(user_lang)
    
    request_id = query.data.split('_')[-1]
    
    # Получаем историю чата
    chat_history = db.get_chat_messages(request_id)
    
    if not chat_history:
        await query.edit_message_text(
            msg.NO_CHAT_HISTORY,
            reply_markup=get_back_keyboard('back_to_requests', user_lang)
        )
        return ConversationHandler.END
    
    # Формируем сообщение с историей
    message = f"💬 {msg.CHAT_HISTORY}\n"
    message += f"📋 {msg.REQUEST_ID}: {request_id}\n\n"
    
    for chat_msg in chat_history[-10:]:  # Последние 10 сообщений
        timestamp = chat_msg.get('timestamp', '')
        sender = chat_msg.get('sender_type', '')
        text = chat_msg.get('message', '')
        message += f"{timestamp}\n{sender}:\n{text}\n\n"
    
    if len(chat_history) > 10:
        message += f"... {msg.MORE_MESSAGES} ({len(chat_history)} {msg.TOTAL})"
    
    keyboard = get_chat_keyboard(user_lang, request_id)
    
    await query.edit_message_text(
        message,
        reply_markup=keyboard
    )
    
    return CHAT_MESSAGING


async def end_chat(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Завершить чат"""
    query = update.callback_query
    await query.answer()
    
    user_lang = context.user_data.get('language', 'am')
    msg = get_messages(user_lang)
    
    # Очищаем данные активного чата
    context.user_data.pop('active_chat_request', None)
    
    await query.edit_message_text(msg.CHAT_ENDED)
    
    return ConversationHandler.END


def get_chat_conversation_handler() -> ConversationHandler:
    """Создать ConversationHandler для чата"""
    return ConversationHandler(
        entry_points=[
            CallbackQueryHandler(start_chat, pattern=r'^chat_start_')
        ],
        states={
            CHAT_MESSAGING: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_chat_message),
                CallbackQueryHandler(view_chat_history, pattern=r'^chat_history_'),
                CallbackQueryHandler(end_chat, pattern=r'^chat_end'),
            ]
        },
        fallbacks=[
            CommandHandler('cancel', end_chat),
            CallbackQueryHandler(end_chat, pattern=r'^back$')
        ],
        per_message=True,
        name='chat_conversation'
    )
