# bot/handlers/chat.py
"""
Обработчик чата между клиентом и сервисным центром
"""

import logging
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes, ConversationHandler, CommandHandler, MessageHandler, CallbackQueryHandler, filters

from bot.keyboards import get_chat_keyboard, get_back_button
from bot.messages import get_message
from database.google_sheets import GoogleSheetsDB

logger = logging.getLogger(__name__)
db = GoogleSheetsDB()

# Состояния для чата
CHAT_MESSAGING = 1


async def start_chat(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Начать чат с СЦ по заявке"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    user_lang = context.user_data.get('language', 'am')
    
    # Получаем request_id из callback_data
    request_id = query.data.split('_')[-1]
    context.user_data['active_chat_request'] = request_id
    
    # Получаем информацию о заявке
    request_data = db.get_request_by_id(request_id)
    
    if not request_data:
        await query.edit_message_text(
            get_message(user_lang, 'request_not_found')
        )
        return ConversationHandler.END
    
    # Проверяем, что пользователь - клиент или СЦ этой заявки
    is_client = str(user_id) == str(request_data.get('client_telegram_id'))
    is_service_center = str(user_id) == str(request_data.get('service_center_telegram_id'))
    
    if not (is_client or is_service_center):
        await query.edit_message_text(
            get_message(user_lang, 'no_chat_access')
        )
        return ConversationHandler.END
    
    # Формируем сообщение о начале чата
    chat_partner = "Сервисный центр" if is_client else "Клиент"
    
    message = f"💬 {get_message(user_lang, 'chat_started')}\n\n"
    message += f"📋 {get_message(user_lang, 'request_id')}: {request_id}\n"
    message += f"👤 {get_message(user_lang, 'chat_with')}: {chat_partner}\n\n"
    message += get_message(user_lang, 'chat_instruction')
    
    keyboard = get_back_button(user_lang)
    
    await query.edit_message_text(
        message,
        reply_markup=keyboard
    )
    
    return CHAT_MESSAGING


async def handle_chat_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Обработка сообщений в чате"""
    user_id = update.effective_user.id
    user_lang = context.user_data.get('language', 'am')
    request_id = context.user_data.get('active_chat_request')
    
    if not request_id:
        await update.message.reply_text(
            get_message(user_lang, 'no_active_chat')
        )
        return ConversationHandler.END
    
    # Получаем данные заявки
    request_data = db.get_request_by_id(request_id)
    
    if not request_data:
        await update.message.reply_text(
            get_message(user_lang, 'request_not_found')
        )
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
    db.add_chat_message(request_id, user_id, sender_type, message_text)
    
    # Отправляем сообщение получателю
    try:
        await context.bot.send_message(
            chat_id=recipient_id,
            text=f"💬 Сообщение по заявке #{request_id}\n\n{forward_message}",
            reply_markup=get_chat_keyboard(user_lang, request_id)
        )
        
        # Подтверждение отправителю
        await update.message.reply_text(
            f"✅ {get_message(user_lang, 'message_sent')}"
        )
        
    except Exception as e:
        logger.error(f"Error sending chat message: {e}")
        await update.message.reply_text(
            get_message(user_lang, 'message_send_error')
        )
    
    return CHAT_MESSAGING


async def view_chat_history(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Просмотр истории чата"""
    query = update.callback_query
    await query.answer()
    
    user_lang = context.user_data.get('language', 'am')
    request_id = query.data.split('_')[-1]
    
    # Получаем историю чата
    chat_history = db.get_chat_history(request_id)
    
    if not chat_history:
        await query.edit_message_text(
            get_message(user_lang, 'no_chat_history'),
            reply_markup=get_back_button(user_lang)
        )
        return ConversationHandler.END
    
    # Формируем сообщение с историей
    message = f"💬 {get_message(user_lang, 'chat_history')}\n"
    message += f"📋 {get_message(user_lang, 'request_id')}: {request_id}\n\n"
    
    for msg in chat_history[-10:]:  # Последние 10 сообщений
        timestamp = msg.get('timestamp', '')
        sender = msg.get('sender_type', '')
        text = msg.get('message', '')
        message += f"{timestamp}\n{sender}:\n{text}\n\n"
    
    if len(chat_history) > 10:
        message += f"... {get_message(user_lang, 'more_messages')} ({len(chat_history)} {get_message(user_lang, 'total')})"
    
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
    
    # Очищаем данные активного чата
    context.user_data.pop('active_chat_request', None)
    
    await query.edit_message_text(
        get_message(user_lang, 'chat_ended')
    )
    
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
        ]
    )
