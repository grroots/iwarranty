#!/usr/bin/env python3
# scripts/setup_webhook.py
"""
Скрипт для установки/удаления webhook для Telegram бота
"""

import os
import sys
import argparse
import requests
from pathlib import Path

# Добавляем корневую директорию в PATH
sys.path.insert(0, str(Path(__file__).parent.parent))

from bot.config import TELEGRAM_BOT_TOKEN, WEBHOOK_URL


def set_webhook(url: str, token: str, drop_pending: bool = False) -> dict:
    """
    Устанавливает webhook для бота
    
    Args:
        url: URL webhook
        token: Токен бота
        drop_pending: Удалить ожидающие обновления
        
    Returns:
        dict: Ответ от Telegram API
    """
    api_url = f"https://api.telegram.org/bot{token}/setWebhook"
    
    data = {
        'url': url,
        'drop_pending_updates': drop_pending,
        'allowed_updates': [
            'message',
            'callback_query',
            'edited_message'
        ]
    }
    
    response = requests.post(api_url, json=data)
    return response.json()


def delete_webhook(token: str, drop_pending: bool = False) -> dict:
    """
    Удаляет webhook
    
    Args:
        token: Токен бота
        drop_pending: Удалить ожидающие обновления
        
    Returns:
        dict: Ответ от Telegram API
    """
    api_url = f"https://api.telegram.org/bot{token}/deleteWebhook"
    
    data = {
        'drop_pending_updates': drop_pending
    }
    
    response = requests.post(api_url, json=data)
    return response.json()


def get_webhook_info(token: str) -> dict:
    """
    Получает информацию о текущем webhook
    
    Args:
        token: Токен бота
        
    Returns:
        dict: Информация о webhook
    """
    api_url = f"https://api.telegram.org/bot{token}/getWebhookInfo"
    response = requests.get(api_url)
    return response.json()


def main():
    """Основная функция скрипта"""
    parser = argparse.ArgumentParser(description='Управление webhook для Telegram бота')
    parser.add_argument(
        'action',
        choices=['set', 'delete', 'info'],
        help='Действие: set (установить), delete (удалить), info (информация)'
    )
    parser.add_argument(
        '--url',
        help='URL webhook (для action=set)',
        default=WEBHOOK_URL
    )
    parser.add_argument(
        '--drop-pending',
        action='store_true',
        help='Удалить ожидающие обновления'
    )
    parser.add_argument(
        '--token',
        help='Токен бота (если не указан, берется из .env)',
        default=TELEGRAM_BOT_TOKEN
    )
    
    args = parser.parse_args()
    
    # Проверка токена
    if not args.token:
        print("❌ Ошибка: Токен бота не найден!")
        print("Убедитесь, что переменная TELEGRAM_BOT_TOKEN установлена в .env")
        sys.exit(1)
    
    print(f"🤖 Telegram Bot Webhook Manager\n")
    
    # Выполняем действие
    if args.action == 'set':
        if not args.url:
            print("❌ Ошибка: URL webhook не указан!")
            print("Используйте --url или установите WEBHOOK_URL в .env")
            sys.exit(1)
        
        print(f"📡 Установка webhook...")
        print(f"URL: {args.url}")
        print(f"Drop pending: {args.drop_pending}\n")
        
        result = set_webhook(args.url, args.token, args.drop_pending)
        
        if result.get('ok'):
            print("✅ Webhook успешно установлен!")
            print(f"Описание: {result.get('description', 'N/A')}")
        else:
            print("❌ Ошибка при установке webhook!")
            print(f"Описание: {result.get('description', 'N/A')}")
            sys.exit(1)
    
    elif args.action == 'delete':
        print(f"🗑️  Удаление webhook...")
        print(f"Drop pending: {args.drop_pending}\n")
        
        result = delete_webhook(args.token, args.drop_pending)
        
        if result.get('ok'):
            print("✅ Webhook успешно удален!")
            print(f"Описание: {result.get('description', 'N/A')}")
        else:
            print("❌ Ошибка при удалении webhook!")
            print(f"Описание: {result.get('description', 'N/A')}")
            sys.exit(1)
    
    elif args.action == 'info':
        print("ℹ️  Получение информации о webhook...\n")
        
        result = get_webhook_info(args.token)
        
        if result.get('ok'):
            info = result.get('result', {})
            print("✅ Информация о webhook:")
            print(f"  URL: {info.get('url', 'не установлен')}")
            print(f"  Pending updates: {info.get('pending_update_count', 0)}")
            print(f"  Max connections: {info.get('max_connections', 'N/A')}")
            print(f"  Allowed updates: {info.get('allowed_updates', [])}")
            
            if info.get('last_error_date'):
                print(f"\n⚠️  Последняя ошибка:")
                print(f"  Дата: {info.get('last_error_date')}")
                print(f"  Сообщение: {info.get('last_error_message', 'N/A')}")
            else:
                print(f"\n✅ Ошибок нет")
        else:
            print("❌ Ошибка при получении информации!")
            print(f"Описание: {result.get('description', 'N/A')}")
            sys.exit(1)
    
    print("\n✨ Готово!")


if __name__ == '__main__':
    main()
