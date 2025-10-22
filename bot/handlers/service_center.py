import logging
from telegram import Update
from telegram.ext import ContextTypes
from bot.messages import get_messages
from bot.config import Config

logger = logging.getLogger(__name__)


async def active_requests_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда просмотра активных заявок"""
    from bot.main import db
    
    user_id = update.effective_user.id
    user = db.get_user(user_id)
    
    if not user:
        await update.message.reply_text("❌ Вы не зарегистрированы. Нажмите /start")
        return
    
    lang = user.get('language', Config.DEFAULT_LANGUAGE)
    msg = get_messages(lang)
    
    requests = db.get_user_requests(user_id, role='SERVICE_CENTER')
    
    if not requests:
        await update.message.reply_text(msg.SC_ACTIVE_REQUESTS_EMPTY)
        return
    
    response = f"📋 Активные заявки ({len(requests)}):\n\n"
    
    for req in requests[:5]:  # Показываем первые 5
        response += f"📱 {req['request_id']}\n"
        response += f"Статус: {req['status']}\n"
        response += f"Устройство: {req['device_brand']} {req['device_model']}\n\n"
    
    await update.message.reply_text(response)


async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда просмотра статистики"""
    from bot.main import db
    from datetime import datetime
    
    user_id = update.effective_user.id
    user = db.get_user(user_id)
    
    if not user:
        await update.message.reply_text("❌ Вы не зарегистрированы. Нажмите /start")
        return
    
    lang = user.get('language', Config.DEFAULT_LANGUAGE)
    msg = get_messages(lang)
    
    # Получаем все заявки СЦ
    all_requests = db.get_user_requests(user_id, role='SERVICE_CENTER')
    
    # Подсчет статистики
    total = len(all_requests)
    active = len([r for r in all_requests if r['status'] not in ['COMPLETED', 'CANCELLED', 'REJECTED']])
    completed = len([r for r in all_requests if r['status'] == 'COMPLETED'])
    rejected = len([r for r in all_requests if r['status'] == 'REJECTED'])
    
    # Заявки за текущий месяц
    current_month = datetime.now().month
    this_month = len([
        r for r in all_requests 
        if datetime.fromisoformat(r['created_at']).month == current_month
    ])
    
    stats_text = msg.SC_STATS.format(
        total=total,
        active=active,
        completed=completed,
        rejected=rejected,
        this_month=this_month
    )
    
    await update.message.reply_text(stats_text, parse_mode='Markdown')


async def price_list_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда управления прайс-листом"""
    from bot.main import db
    
    user_id = update.effective_user.id
    user = db.get_user(user_id)
    
    if not user:
        await update.message.reply_text("❌ Вы не зарегистрированы. Нажмите /start")
        return
    
    lang = user.get('language', Config.DEFAULT_LANGUAGE)
    msg = get_messages(lang)
    
    # Получаем прайс-лист
    price_list = db.get_price_list(user_id)
    
    if not price_list:
        await update.message.reply_text(
            msg.PRICE_LIST_EMPTY + "\n\n📝 Полная реализация управления прайс-листом будет в следующих файлах."
        )
        return
    
    response = msg.PRICE_LIST_VIEW.format(
        items="\n".join([
            f"• {item['service_name']}: {item['price_min']}-{item['price_max']} AMD"
            for item in price_list
        ]),
        count=len(price_list)
    )
    
    await update.message.reply_text(response)


async def sc_callbacks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик callback-запросов от сервисных центров"""
    query = update.callback_query
    await query.answer()
    
    # Заглушка - полная реализация в следующих файлах
    await query.edit_message_text(
        "Обработка callback-запросов СЦ будет реализована в следующих файлах."
    )