import logging
from telegram import Update
from telegram.ext import ContextTypes
from bot import database_instance
from bot.messages import get_messages
from bot.config import Config

logger = logging.getLogger(__name__)


async def new_request_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Перенаправление на FSM - эта функция не должна вызываться"""
    logger.warning("new_request_command вызвана напрямую - используйте FSM!")
    await update.message.reply_text(
        "⚠️ Пожалуйста, используйте команду /new_request или кнопку меню"
    )


async def my_requests_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда просмотра своих заявок"""
    # ✅ Получаем db из модуля database_instance
    db = database_instance.get_db()
    
    if not db:
        logger.error("База данных не инициализирована!")
        await update.message.reply_text("❌ Ошибка инициализации. Попробуйте позже.")
        return
    
    user_id = update.effective_user.id
    user = db.get_user(user_id)
    
    if not user:
        await update.message.reply_text("❌ Вы не зарегистрированы. Нажмите /start")
        return
    
    lang = user.get('language', Config.DEFAULT_LANGUAGE)
    msg = get_messages(lang)
    
    try:
        requests = db.get_user_requests(user_id, role='CLIENT')
        
        if not requests:
            await update.message.reply_text(msg.MY_REQUESTS_EMPTY)
            return
        
        response = f"📋 {msg.MY_REQUESTS_LIST.format(count=len(requests))}\n\n"
        
        for req in requests[:5]:  # Показываем первые 5
            status_emoji = {
                'NEW': '🆕',
                'ACCEPTED': '✅',
                'IN_PROGRESS': '🔧',
                'COMPLETED': '✅',
                'REJECTED': '❌',
                'CANCELLED': '🚫'
            }.get(req['status'], '📱')
            
            response += f"{status_emoji} {req['request_id']}\n"
            response += f"Статус: {req['status']}\n"
            response += f"Устройство: {req['device_brand']} {req['device_model']}\n"
            response += f"СЦ: {req.get('service_center_name', 'Не назначен')}\n"
            response += "─" * 30 + "\n\n"
        
        if len(requests) > 5:
            response += f"\n... и еще {len(requests) - 5} заявок"
        
        await update.message.reply_text(response)
        
    except Exception as e:
        logger.error(f"Error fetching user requests: {e}")
        await update.message.reply_text(
            "❌ Ошибка при получении списка заявок. Попробуйте позже."
        )


async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Обработчик загрузки фотографий
    
    TODO: Реализовать:
    - Сохранение file_id фото
    - Валидация размера (макс 5MB)
    - Ограничение количества (до 3 фото)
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
        await update.message.reply_text("❌ Вы не зарегистрированы. Нажмите /start")
        return
    
    # Получаем file_id самого большого фото
    photo = update.message.photo[-1]
    file_id = photo.file_id
    file_size = photo.file_size
    
    logger.info(f"Received photo from user {user_id}: file_id={file_id}, size={file_size}")
    
    # TODO: Сохранить в context для FSM создания заявки
    if 'request_photos' not in context.user_data:
        context.user_data['request_photos'] = []
    
    context.user_data['request_photos'].append(file_id)
    
    await update.message.reply_text(
        f"📸 Фото получено (размер: {file_size / 1024:.1f} KB)\n"
        f"Загружено фото: {len(context.user_data['request_photos'])}/3\n\n"
        "📝 Полная реализация обработки фото будет в следующей итерации."
    )


# ❌ УДАЛЕНО: Заглушка client_callbacks
# Callback-запросы клиента будут обработаны в будущих версиях
# В MVP версии клиент использует только FSM для создания заявки
