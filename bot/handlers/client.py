import logging
from telegram import Update
from telegram.ext import ContextTypes
from bot.messages import get_messages
from bot.config import Config

logger = logging.getLogger(__name__)


async def new_request_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда создания новой заявки"""
    # Импортируем db здесь, чтобы избежать циклических импортов
    from bot.main import db
    
    user_id = update.effective_user.id
    user = db.get_user(user_id)
    
    if not user:
        await update.message.reply_text("❌ Вы не зарегистрированы. Нажмите /start")
        return
    
    lang = user.get('language', Config.DEFAULT_LANGUAGE)
    msg = get_messages(lang)
    
    await update.message.reply_text(
        msg.REQUEST_START + "\n\n📝 Полная реализация будет в следующих файлах.",
        parse_mode='Markdown'
    )


async def my_requests_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда просмотра своих заявок"""
    from bot.main import db
    
    user_id = update.effective_user.id
    user = db.get_user(user_id)
    
    if not user:
        await update.message.reply_text("❌ Вы не зарегистрированы. Нажмите /start")
        return
    
    lang = user.get('language', Config.DEFAULT_LANGUAGE)
    msg = get_messages(lang)
    
    requests = db.get_user_requests(user_id, role='CLIENT')
    
    if not requests:
        await update.message.reply_text(msg.MY_REQUESTS_EMPTY)
        return
    
    response = msg.MY_REQUESTS_LIST.format(count=len(requests))
    
    for req in requests[:5]:  # Показываем первые 5
        response += f"\n\n📱 {req['request_id']}\n"
        response += f"Статус: {req['status']}\n"
        response += f"Устройство: {req['device_brand']} {req['device_model']}"
    
    await update.message.reply_text(response)


async def find_service_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда поиска сервисного центра"""
    from bot.main import db
    
    user_id = update.effective_user.id
    user = db.get_user(user_id)
    
    if not user:
        await update.message.reply_text("❌ Вы не зарегистрированы. Нажмите /start")
        return
    
    await update.message.reply_text(
        "🔍 Поиск сервисных центров\n\n📝 Полная реализация будет в следующих файлах."
    )


async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик загрузки фотографий"""
    await update.message.reply_text(
        "📸 Фото получено. Полная реализация загрузки фото будет в следующих файлах."
    )


async def client_callbacks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик callback-запросов от клиентов"""
    query = update.callback_query
    await query.answer()
    
    # Заглушка - полная реализация в следующих файлах
    await query.edit_message_text(
        "Обработка callback-запросов клиентов будет реализована в следующих файлах."
    )