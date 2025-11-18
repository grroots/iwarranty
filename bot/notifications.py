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
    get_accept_reject_keyboard,  # ✅ ИСПРАВЛЕНО
    get_chat_keyboard
)
from bot.messages import get_messages  # ✅ ИСПРАВЛЕНО
from database.google_sheets import GoogleSheetsDB

logger = logging.getLogger(__name__)


class NotificationService:
    """Сервис для отправки уведомлений"""
    
    def __init__(self, bot: Bot, db):
        self.bot = bot
        self.db = db
    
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
            request_data = self.db.get_request_by_id(request_id)
            
            if not request_data:
                logger.error(f"Request {request_id} not found for notification")
                return False
            
            # Получаем язык СЦ
            sc_data = self.db.get_service_center_by_telegram_id(service_center_id)
            sc_lang = sc_data.get('language', 'am') if sc_data else 'am'
            
            # ✅ ИСПРАВЛЕНО: Используем get_messages
            msg = get_messages(sc_lang)
            
            # Формируем сообщение
            message = f"🔔 Новая заявка!\n\n"
            message += f"📋 ID: {request_id}\n"
            message += f"📱 Устройство: {request_data.get('device_name', 'N/A')}\n"
            message += f"🔧 Проблема: {request_data.get('problem_description', 'N/A')}\n"
            message += f"📍 Район: {request_data.get('district', 'N/A')}\n"
            
            # ✅ ИСПРАВЛЕНО: Используем правильную функцию клавиатуры
            keyboard = get_accept_reject_keyboard(request_id, sc_lang)
            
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
            request_data = self.db.get_request_by_id(request_id)
            
            if not request_data:
                logger.error(f"Request {request_id} not found for status notification")
                return False
            
            # Получаем язык клиента
            client_data = self.db.get_user_by_telegram_id(client_id)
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
            message = f"{emoji} Статус заявки изменен!\n\n"
            message += f"📋 ID заявки: {request_id}\n"
            message += f"📱 Устройство: {request_data.get('device_name', 'N/A')}\n"
            message += f"📊 Новый статус: {new_status}\n"
            
            if additional_info:
                message += f"\n💬 Комментарий:\n{additional_info}\n"
            
            keyboard = get_request_details_keyboard(request_id, 'client', new_status, client_lang)
            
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
            user_data = self.db.get_user_by_telegram_id(recipient_id)
            user_lang = user_data.get('language', 'am') if user_data else 'am'
            
            # Формируем сообщение
            message = f"💬 Новое сообщение!\n\n"
            message += f"📋 ID заявки: {request_id}\n"
            message += f"👤 От: {sender_type}\n\n"
            message += f"💭 {message_text[:200]}..."  # Первые 200 символов
            
            keyboard = get_chat_keyboard(request_id, user_lang)
            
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
            sc_data = self.db.get_service_center_by_telegram_id(service_center_id)
            sc_lang = sc_data.get('language', 'am') if sc_data else 'am'
            
            remaining = limit - current_count
            percentage = (current_count / limit) * 100
            
            message = f"⚠️ Предупреждение о лимите!\n\n"
            message += f"📊 Использовано: {current_count}/{limit}\n"
            message += f"📈 Процент: {percentage:.1f}%\n"
            message += f"⏳ Осталось: {remaining}\n\n"
            message += "Вы приближаетесь к месячному лимиту заявок!"
            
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
            sc_data = self.db.get_service_center_by_telegram_id(service_center_id)
            sc_lang = sc_data.get('language', 'am') if sc_data else 'am'
            
            message = f"🚫 Достигнут месячный лимит!\n\n"
            message += "Вы достигли месячного лимита заявок. Новые заявки не будут приходить до начала следующего месяца."
            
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