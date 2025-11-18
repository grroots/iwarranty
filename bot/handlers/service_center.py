# bot/handlers/service_center.py
"""
Обработчики команд для сервисного центра
✅ ИСПРАВЛЕНО: Добавлена функция back_to_active_requests для кнопки "Назад"
"""

import logging
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes
from bot import database_instance
from bot.messages import get_messages
from bot.config import Config
from bot.keyboards import get_accept_reject_keyboard
from datetime import datetime

logger = logging.getLogger(__name__)


async def active_requests_command(update: Update, context: ContextTypes.DEFAULT_TYPE, edit_message: bool = False):
    """
    Команда просмотра активных заявок
    
    Args:
        update: Update объект
        context: Context объект
        edit_message: True если нужно редактировать существующее сообщение (для callback)
    """
    # ✅ Получаем db из модуля database_instance
    db = database_instance.get_db()
    
    if not db:
        logger.error("База данных не инициализирована!")
        error_msg = "❌ Ошибка инициализации. Попробуйте позже."
        
        if edit_message and update.callback_query:
            await update.callback_query.edit_message_text(error_msg)
        else:
            await update.message.reply_text(error_msg)
        return
    
    user_id = update.effective_user.id
    user = db.get_user(user_id)
    
    if not user:
        error_msg = "❌ Вы не зарегистрированы. Нажмите /start"
        if edit_message and update.callback_query:
            await update.callback_query.edit_message_text(error_msg)
        else:
            await update.message.reply_text(error_msg)
        return
    
    if user.get('role') != 'SERVICE_CENTER':
        error_msg = "❌ Эта команда доступна только для сервисных центров"
        if edit_message and update.callback_query:
            await update.callback_query.edit_message_text(error_msg)
        else:
            await update.message.reply_text(error_msg)
        return
    
    lang = user.get('language', Config.DEFAULT_LANGUAGE)
    msg = get_messages(lang)
    
    try:
        requests = db.get_user_requests(user_id, role='SERVICE_CENTER')
        
        # Фильтруем только активные заявки
        active_requests = [
            r for r in requests 
            if r['status'] not in ['COMPLETED', 'CANCELLED', 'REJECTED']
        ]
        
        if not active_requests:
            response = msg.SC_ACTIVE_REQUESTS_EMPTY
            
            if edit_message and update.callback_query:
                await update.callback_query.edit_message_text(response)
            else:
                await update.message.reply_text(response)
            return
        
        # Формируем список заявок с кнопками
        response = f"📋 *Активные заявки* ({len(active_requests)})\n\n"
        
        keyboard = []
        
        for req in active_requests[:10]:  # Показываем первые 10
            status_emoji = {
                'NEW': '🆕',
                'ACCEPTED': '✅',
                'DIAGNOSTICS': '🔍',
                'WAITING_APPROVAL': '⏳',
                'IN_REPAIR': '🔧',
                'READY': '✨'
            }.get(req['status'], '📱')
            
            response += f"{status_emoji} *ID:* {req['request_id']}\n"
            response += f"📊 Статус: {req['status']}\n"
            response += f"📱 Устройство: {req['device_brand']} {req['device_model']}\n"
            response += f"👤 Клиент: {req.get('client_name', 'Не указан')}\n"
            response += f"📞 Телефон: {req.get('client_phone', 'Не указан')}\n"
            response += "─" * 30 + "\n\n"
            
            # Добавляем кнопку для просмотра деталей или действий
            if req['status'] == 'NEW':
                # Для новых заявок - кнопка с принять/отклонить
                keyboard.append([
                    InlineKeyboardButton(
                        f"🆕 {req['request_id']}",
                        callback_data=f"view_request_{req['request_id']}"
                    )
                ])
            else:
                # Для остальных - просто просмотр
                keyboard.append([
                    InlineKeyboardButton(
                        f"{status_emoji} {req['request_id']}",
                        callback_data=f"view_request_{req['request_id']}"
                    )
                ])
        
        if len(active_requests) > 10:
            response += f"\n📝 _Показаны первые 10 из {len(active_requests)} заявок_"
        
        reply_markup = InlineKeyboardMarkup(keyboard) if keyboard else None
        
        if edit_message and update.callback_query:
            await update.callback_query.edit_message_text(
                response, 
                parse_mode='Markdown',
                reply_markup=reply_markup
            )
        else:
            await update.message.reply_text(
                response, 
                parse_mode='Markdown',
                reply_markup=reply_markup
            )
        
    except Exception as e:
        logger.error(f"Error fetching SC requests: {e}")
        error_msg = "❌ Ошибка при получении списка заявок. Попробуйте позже."
        
        if edit_message and update.callback_query:
            await update.callback_query.edit_message_text(error_msg)
        else:
            await update.message.reply_text(error_msg)


async def back_to_active_requests(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    ✅ НОВАЯ ФУНКЦИЯ: Вернуться к списку активных заявок
    
    Вызывается при нажатии кнопки "🔙 Назад" из детального просмотра заявки
    Callback pattern: r'^back_to_requests$'
    """
    query = update.callback_query
    await query.answer()
    
    logger.info(f"✅ CALLBACK: back_to_requests | user={update.effective_user.id}")
    
    # Вызываем команду просмотра активных заявок с флагом edit_message=True
    await active_requests_command(update, context, edit_message=True)


async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда просмотра статистики"""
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
    
    if user.get('role') != 'SERVICE_CENTER':
        await update.message.reply_text("❌ Эта команда доступна только для сервисных центров")
        return
    
    lang = user.get('language', Config.DEFAULT_LANGUAGE)
    msg = get_messages(lang)
    
    try:
        # Получаем все заявки СЦ
        all_requests = db.get_user_requests(user_id, role='SERVICE_CENTER')
        
        # Подсчет статистики
        total = len(all_requests)
        active = len([r for r in all_requests if r['status'] not in ['COMPLETED', 'CANCELLED', 'REJECTED']])
        completed = len([r for r in all_requests if r['status'] == 'COMPLETED'])
        rejected = len([r for r in all_requests if r['status'] == 'REJECTED'])
        
        # Заявки за текущий месяц
        current_month = datetime.now().month
        current_year = datetime.now().year
        
        this_month = 0
        for r in all_requests:
            try:
                created = datetime.fromisoformat(r['created_at'])
                if created.month == current_month and created.year == current_year:
                    this_month += 1
            except:
                pass
        
        # Получаем информацию о СЦ для лимитов
        sc_info = db.get_service_center(user_id)
        monthly_limit = sc_info.get('monthly_limit', 0) if sc_info else 0
        current_count = sc_info.get('current_month_count', 0) if sc_info else 0
        
        # Формируем ответ
        stats_text = f"📊 *Статистика СЦ*\n\n"
        stats_text += f"📈 *Общая статистика:*\n"
        stats_text += f"  • Всего заявок: *{total}*\n"
        stats_text += f"  • Активных: *{active}*\n"
        stats_text += f"  • Завершено: *{completed}*\n"
        stats_text += f"  • Отклонено: *{rejected}*\n\n"
        
        stats_text += f"📅 *За текущий месяц:*\n"
        stats_text += f"  • Принято заявок: *{current_count}*\n"
        
        if monthly_limit > 0:
            remaining = monthly_limit - current_count
            usage_percent = (current_count / monthly_limit) * 100
            
            stats_text += f"  • Месячный лимит: *{monthly_limit}*\n"
            stats_text += f"  • Осталось: *{remaining}*\n"
            stats_text += f"  • Использовано: *{usage_percent:.1f}%*\n\n"
            
            # Добавляем предупреждение если > 80%
            if usage_percent >= 80:
                if usage_percent >= 100:
                    stats_text += "⚠️ *Лимит исчерпан!*\n"
                else:
                    stats_text += "⚠️ *Внимание: Достигнуто 80% лимита*\n"
        else:
            stats_text += f"  • Месячный лимит: *Не установлен*\n\n"
        
        # Процент завершения
        if total > 0:
            completion_rate = (completed / total) * 100
            stats_text += f"✅ *Процент завершения:* {completion_rate:.1f}%"
        
        await update.message.reply_text(stats_text, parse_mode='Markdown')
        
    except Exception as e:
        logger.error(f"Error calculating stats: {e}")
        await update.message.reply_text(
            "❌ Ошибка при подсчете статистики. Попробуйте позже."
        )


async def price_list_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Команда управления прайс-листом
    
    TODO: Реализовать:
    - FSM добавления услуги
    - Редактирование цен
    - Удаление услуг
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
    
    if user.get('role') != 'SERVICE_CENTER':
        await update.message.reply_text("❌ Эта команда доступна только для сервисных центров")
        return
    
    lang = user.get('language', Config.DEFAULT_LANGUAGE)
    msg = get_messages(lang)
    
    try:
        # Получаем прайс-лист
        price_list = db.get_price_list(sc_telegram_id=user_id)
        
        if not price_list:
            await update.message.reply_text(
                f"{msg.PRICE_LIST_EMPTY}\n\n"
                "📝 Полная реализация управления прайс-листом будет добавлена в следующей итерации."
            )
            return
        
        response = f"💰 *Прайс-лист* ({len(price_list)} позиций)\n\n"
        
        for item in price_list:
            service_name = item.get('service_name', 'Услуга')
            price_min = item.get('price_min', 0)
            price_max = item.get('price_max', 0)
            
            response += f"• {service_name}\n"
            response += f"  {price_min:,} - {price_max:,} AMD\n\n"
        
        response += "\n📝 Для редактирования прайс-листа используйте веб-панель администратора"
        
        await update.message.reply_text(response, parse_mode='Markdown')
        
    except Exception as e:
        logger.error(f"Error fetching price list: {e}")
        await update.message.reply_text(
            "❌ Ошибка при получении прайс-листа. Попробуйте позже."
        )


# ================================================================
# ПРИМЕЧАНИЕ: Callback-запросы для управления заявками
# ================================================================
# Следующие callbacks обрабатываются в service_center_fsm.py:
# - accept_request() для pattern r'^accept_'
# - reject_request() для pattern r'^reject_'  
# - view_request_details() для pattern r'^view_request_'
# - get_update_status_handler() для FSM обновления статуса
# ================================================================