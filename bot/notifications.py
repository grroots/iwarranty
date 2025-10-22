# bot/notifications.py
"""
Система уведомлений для клиентов и сервисных центров
"""

import logging
from typing import Optional
from telegram import Bot
from telegram.error import TelegramError

from bot.keyboards import (
    get_request_details_keyboard,
    get_service_center_request_keyboard,
    get_chat_keyboard
)
from bot.messages import get_message
from database.google_sheets import GoogleSheetsDB

logger = logging.getLogger(__name__)
db = GoogleSheetsDB()


class NotificationService:
    """Сервис для отправки уведомлений"""
    
    def __init__(self, bot: Bot):
        self.bot = bot
    
    async def notify_new_request(self, request_id: str, service_center_id: int) -> bool:
        """
        Уведомить СЦ о новой заявке
        
        Args:
            request_id: ID заявки
            service_center_id: Telegram ID сервисного центра
            
        Returns:
            bool: True если уведомление отправлено успешно
        """
        try:
            request_data = db.get_request_by_id(request_id)
            
            if not request_data:
                logger.error(f"Request {request_id} not found for notification")
                return False
            
            # Получаем язык СЦ
            sc_data = db.get_service_center_by_telegram_id(service_center_id)
            sc_lang = sc_data.get('language', 'am') if sc_data else 'am'
            
            # Формируем сообщение
            message = f"🔔 {get_message(sc_lang, 'new_request')}\n\n"
            message += f"📋 ID: {request_id}\n"
            message += f"📱 {get_message(sc_lang, 'device')}: {request_data.get('device_name', 'N/A')}\n"
            message += f"🔧 {get_message(sc_lang, 'problem')}: {request_data.get('problem_description', 'N/A')}\n"
            message += f"💰 {get_message(sc_lang, 'expected_price')}: {request_data.get('expected_price', 'N/A')} AMD\n"
            message += f"📍 {get_message(sc_lang, 'district')}: {request_data.get('district', 'N/A')}\n"
            
            keyboard = get_service_center_request_keyboard(sc_lang, request_id)
            
            await self.bot.send_message(
                chat_id=service_center_id,
                text=message,
                reply_markup=keyboard
            )
            
            logger.info(f"Notification sent to SC {service_center_id} for request {request_id}")
            return True
            
        except TelegramError as e:
            logger.error(f"Telegram error sending notification: {e}")
            return False
        except Exception as e:
            logger.error(f"Error sending new request notification: {e}")
            return False
    
    async def notify_status_change(
        self, 
        request_id: str, 
        new_status: str, 
        client_id: int,
        additional_info: Optional[str] = None
    ) -> bool:
        """
        Уведомить клиента об изменении статуса заявки
        
        Args:
            request_id: ID заявки
            new_status: Новый статус
            client_id: Telegram ID клиента
            additional_info: Дополнительная информация
            
        Returns:
            bool: True если уведомление отправлено успешно
        """
        try:
            request_data = db.get_request_by_id(request_id)
            
            if not request_data:
                logger.error(f"Request {request_id} not found for status notification")
                return False
            
            # Получаем язык клиента
            client_data = db.get_user_by_telegram_id(client_id)
            client_lang = client_data.get('language', 'am') if client_data else 'am'
            
            # Эмодзи для статусов
            status_emoji = {
                'Новая': '🆕',
                'В обработке': '⏳',
                'Ожидает клиента': '⏸️',
                'Завершена': '✅',
                'Отклонена': '❌'
            }
            
            emoji = status_emoji.get(new_status, '📋')
            
            # Формируем сообщение
            message = f"{emoji} {get_message(client_lang, 'status_changed')}\n\n"
            message += f"📋 {get_message(client_lang, 'request_id')}: {request_id}\n"
            message += f"📱 {get_message(client_lang, 'device')}: {request_data.get('device_name', 'N/A')}\n"
            message += f"📊 {get_message(client_lang, 'new_status')}: {new_status}\n"
            
            if additional_info:
                message += f"\n💬 {get_message(client_lang, 'comment')}:\n{additional_info}\n"
            
            keyboard = get_request_details_keyboard(client_lang, request_id)
            
            await self.bot.send_message(
                chat_id=client_id,
                text=message,
                reply_markup=keyboard
            )
            
            logger.info(f"Status change notification sent to client {client_id} for request {request_id}")
            return True
            
        except TelegramError as e:
            logger.error(f"Telegram error sending status notification: {e}")
            return False
        except Exception as e:
            logger.error(f"Error sending status change notification: {e}")
            return False
    
    async def notify_new_message(
        self, 
        request_id: str, 
        recipient_id: int,
        sender_type: str,
        message_text: str
    ) -> bool:
        """
        Уведомить о новом сообщении в чате
        
        Args:
            request_id: ID заявки
            recipient_id: Telegram ID получателя
            sender_type: Тип отправителя (Клиент/СЦ)
            message_text: Текст сообщения
            
        Returns:
            bool: True если уведомление отправлено успешно
        """
        try:
            # Получаем язык получателя
            user_data = db.get_user_by_telegram_id(recipient_id)
            user_lang = user_data.get('language', 'am') if user_data else 'am'
            
            # Формируем сообщение
            message = f"💬 {get_message(user_lang, 'new_message')}\n\n"
            message += f"📋 {get_message(user_lang, 'request_id')}: {request_id}\n"
            message += f"👤 {get_message(user_lang, 'from')}: {sender_type}\n\n"
            message += f"💭 {message_text[:200]}..."  # Первые 200 символов
            
            keyboard = get_chat_keyboard(user_lang, request_id)
            
            await self.bot.send_message(
                chat_id=recipient_id,
                text=message,
                reply_markup=keyboard
            )
            
            logger.info(f"New message notification sent to {recipient_id} for request {request_id}")
            return True
            
        except TelegramError as e:
            logger.error(f"Telegram error sending message notification: {e}")
            return False
        except Exception as e:
            logger.error(f"Error sending new message notification: {e}")
            return False
    
    async def notify_monthly_limit_warning(
        self, 
        service_center_id: int,
        current_count: int,
        limit: int
    ) -> bool:
        """
        Уведомить СЦ о приближении к месячному лимиту
        
        Args:
            service_center_id: Telegram ID сервисного центра
            current_count: Текущее количество заявок
            limit: Лимит заявок
            
        Returns:
            bool: True если уведомление отправлено успешно
        """
        try:
            sc_data = db.get_service_center_by_telegram_id(service_center_id)
            sc_lang = sc_data.get('language', 'am') if sc_data else 'am'
            
            remaining = limit - current_count
            percentage = (current_count / limit) * 100
            
            message = f"⚠️ {get_message(sc_lang, 'limit_warning')}\n\n"
            message += f"📊 {get_message(sc_lang, 'current_usage')}: {current_count}/{limit}\n"
            message += f"📈 {get_message(sc_lang, 'percentage')}: {percentage:.1f}%\n"
            message += f"⏳ {get_message(sc_lang, 'remaining')}: {remaining}\n\n"
            message += get_message(sc_lang, 'limit_warning_text')
            
            await self.bot.send_message(
                chat_id=service_center_id,
                text=message
            )
            
            logger.info(f"Limit warning sent to SC {service_center_id}")
            return True
            
        except TelegramError as e:
            logger.error(f"Telegram error sending limit warning: {e}")
            return False
        except Exception as e:
            logger.error(f"Error sending limit warning: {e}")
            return False
    
    async def notify_monthly_limit_reached(self, service_center_id: int) -> bool:
        """
        Уведомить СЦ о достижении месячного лимита
        
        Args:
            service_center_id: Telegram ID сервисного центра
            
        Returns:
            bool: True если уведомление отправлено успешно
        """
        try:
            sc_data = db.get_service_center_by_telegram_id(service_center_id)
            sc_lang = sc_data.get('language', 'am') if sc_data else 'am'
            
            message = f"🚫 {get_message(sc_lang, 'limit_reached')}\n\n"
            message += get_message(sc_lang, 'limit_reached_text')
            
            await self.bot.send_message(
                chat_id=service_center_id,
                text=message
            )
            
            logger.info(f"Limit reached notification sent to SC {service_center_id}")
            return True
            
        except TelegramError as e:
            logger.error(f"Telegram error sending limit reached: {e}")
            return False
        except Exception as e:
            logger.error(f"Error sending limit reached notification: {e}")
            return False
