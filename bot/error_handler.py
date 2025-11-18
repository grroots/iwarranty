# bot/error_handler.py
"""
Централизованная обработка ошибок бота
"""

import logging
import traceback
from telegram import Update
from telegram.ext import ContextTypes
from telegram.error import (
    TelegramError,
    NetworkError,
    TimedOut,
    BadRequest,
    Forbidden,
    ChatMigrated,
    RetryAfter
)

from bot.config import Config
from bot.messages import get_messages

logger = logging.getLogger(__name__)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Централизованный обработчик ошибок для бота
    
    Args:
        update: Объект обновления Telegram
        context: Контекст приложения
    """
    # Получаем язык пользователя
    user_lang = 'am'  # Язык по умолчанию
    
    if isinstance(update, Update) and update.effective_user:
        user_lang = context.user_data.get('language', 'am')
    
    msg = get_messages(user_lang)
    
    # Логируем ошибку
    logger.error(f"Exception while handling update {update}:")
    logger.error(traceback.format_exc())
    
    # Получаем информацию об ошибке
    error = context.error
    error_message = msg.ERROR_OCCURRED
    
    # Обрабатываем разные типы ошибок
    if isinstance(error, NetworkError):
        logger.error("Network error occurred")
        error_message = msg.NETWORK_ERROR
    
    elif isinstance(error, TimedOut):
        logger.error("Request timed out")
        error_message = msg.TIMEOUT_ERROR
    
    elif isinstance(error, BadRequest):
        logger.error(f"Bad request: {error}")
        error_message = msg.BAD_REQUEST_ERROR
        
        # Специальная обработка для конкретных BadRequest ошибок
        if "Message is not modified" in str(error):
            # Игнорируем эту ошибку (часто происходит при повторном нажатии кнопки)
            return
        elif "Message to edit not found" in str(error):
            logger.warning("Message to edit not found - skipping")
            return
    
    elif isinstance(error, Forbidden):
        logger.error(f"Forbidden error: {error}")
        # Пользователь заблокировал бота
        if isinstance(update, Update) and update.effective_user:
            user_id = update.effective_user.id
            logger.info(f"User {user_id} has blocked the bot")
        return  # Не отправляем сообщение, т.к. бот заблокирован
    
    elif isinstance(error, ChatMigrated):
        logger.error(f"Chat migrated to: {error.new_chat_id}")
        # Обработка миграции чата (для супергрупп)
        return
    
    elif isinstance(error, RetryAfter):
        logger.warning(f"Flood control exceeded. Retry after {error.retry_after} seconds")
        error_message = msg.FLOOD_ERROR
    
    elif isinstance(error, TelegramError):
        logger.error(f"Telegram error: {error}")
        error_message = msg.TELEGRAM_ERROR
    
    else:
        # Неизвестная ошибка
        logger.error(f"Unknown error: {error}")
        error_message = msg.UNKNOWN_ERROR
    
    # Отправляем сообщение об ошибке пользователю
    try:
        if isinstance(update, Update):
            if update.callback_query:
                await update.callback_query.answer()
                await update.callback_query.message.reply_text(error_message)
            elif update.message:
                await update.message.reply_text(error_message)
            elif update.effective_message:
                await update.effective_message.reply_text(error_message)
    except Exception as e:
        logger.error(f"Failed to send error message to user: {e}")
    
    # Отправка критических ошибок администраторам (опционально)
    if should_notify_admins(error):
        await notify_admins(context, update, error)


def should_notify_admins(error: Exception) -> bool:
    """
    Определяет, нужно ли уведомлять администраторов об ошибке
    
    Args:
        error: Объект исключения
        
    Returns:
        bool: True если нужно уведомить администраторов
    """
    # Не уведомляем об обычных ошибках пользователей
    if isinstance(error, (BadRequest, Forbidden, RetryAfter)):
        return False
    
    # Уведомляем о серьезных ошибках
    if isinstance(error, (NetworkError, TimedOut)):
        return True
    
    # Уведомляем о неизвестных ошибках
    if not isinstance(error, TelegramError):
        return True
    
    return False


async def notify_admins(
    context: ContextTypes.DEFAULT_TYPE, 
    update: object, 
    error: Exception
) -> None:
    """
    Отправляет уведомление администраторам о критической ошибке
    
    Args:
        context: Контекст приложения
        update: Объект обновления
        error: Объект исключения
    """
    try:
        # Получаем список ID администраторов из конфига
        admin_ids = Config.ADMIN_TELEGRAM_IDS  # ✅ ИСПРАВЛЕНО
        
        if not admin_ids:
            return
        
        # Формируем сообщение об ошибке
        error_text = (
            f"🚨 <b>Critical Error</b>\n\n"
            f"<b>Error Type:</b> {type(error).__name__}\n"
            f"<b>Error Message:</b> {str(error)}\n\n"
        )
        
        if isinstance(update, Update) and update.effective_user:
            error_text += (
                f"<b>User:</b> {update.effective_user.id} "
                f"(@{update.effective_user.username or 'N/A'})\n"
            )
        
        if isinstance(update, Update) and update.effective_message:
            error_text += f"<b>Message:</b> {update.effective_message.text[:100]}\n"
        
        # Добавляем traceback (обрезаем до 500 символов)
        tb = traceback.format_exc()
        if len(tb) > 500:
            tb = tb[-500:]
        
        error_text += f"\n<code>{tb}</code>"
        
        # Отправляем уведомление каждому администратору
        for admin_id in admin_ids:
            try:
                await context.bot.send_message(
                    chat_id=admin_id,
                    text=error_text,
                    parse_mode='HTML'
                )
            except Exception as e:
                logger.error(f"Failed to notify admin {admin_id}: {e}")
                
    except Exception as e:
        logger.error(f"Error in notify_admins: {e}")


class ErrorMessages:
    """Класс для хранения сообщений об ошибках"""
    
    @staticmethod
    def get_user_friendly_message(error: Exception, lang: str = 'am') -> str:
        """
        Возвращает понятное пользователю сообщение об ошибке
        
        Args:
            error: Объект исключения
            lang: Код языка
            
        Returns:
            str: Сообщение об ошибке
        """
        error_type = type(error).__name__
        msg = get_messages(lang)
        
        messages = {
            'NetworkError': msg.NETWORK_ERROR,
            'TimedOut': msg.TIMEOUT_ERROR,
            'BadRequest': msg.BAD_REQUEST_ERROR,
            'Forbidden': msg.BOT_BLOCKED_ERROR,
            'RetryAfter': msg.FLOOD_ERROR,
        }
        
        return messages.get(error_type, msg.UNKNOWN_ERROR)