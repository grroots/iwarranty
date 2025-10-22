# ========================================
# utils/helpers.py
# ========================================
"""
Вспомогательные функции общего назначения
"""

import uuid
from datetime import datetime
from typing import Optional, List
import hashlib


def generate_request_id() -> str:
    """
    Генерирует уникальный ID для заявки
    
    Returns:
        str: Уникальный ID вида 'WB-20251011-XXXX'
        
    Examples:
        >>> generate_request_id()
        'WB-20251011-A3F9'
    """
    date_part = datetime.now().strftime('%Y%m%d')
    unique_part = uuid.uuid4().hex[:4].upper()
    return f"WB-{date_part}-{unique_part}"


def validate_photo_size(file_size: int, max_size_mb: int = 10) -> bool:
    """
    Проверяет размер фото
    
    Args:
        file_size: Размер файла в байтах
        max_size_mb: Максимальный размер в МБ
        
    Returns:
        bool: True если размер допустим
    """
    max_size_bytes = max_size_mb * 1024 * 1024
    return file_size <= max_size_bytes


def truncate_text(text: str, max_length: int = 100, suffix: str = '...') -> str:
    """
    Обрезает текст до указанной длины
    
    Args:
        text: Исходный текст
        max_length: Максимальная длина
        suffix: Суффикс для обрезанного текста
        
    Returns:
        str: Обрезанный текст
        
    Examples:
        >>> truncate_text('Very long text here', 10)
        'Very lo...'
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def sanitize_filename(filename: str) -> str:
    """
    Очищает имя файла от недопустимых символов
    
    Args:
        filename: Исходное имя файла
        
    Returns:
        str: Безопасное имя файла
    """
    import re
    # Убираем недопустимые символы
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Ограничиваем длину
    name, ext = filename.rsplit('.', 1) if '.' in filename else (filename, '')
    if len(name) > 50:
        name = name[:50]
    return f"{name}.{ext}" if ext else name


def calculate_hash(text: str) -> str:
    """
    Вычисляет SHA-256 хеш текста
    
    Args:
        text: Исходный текст
        
    Returns:
        str: Хеш в hex формате
    """
    return hashlib.sha256(text.encode()).hexdigest()


def chunk_list(lst: List, chunk_size: int) -> List[List]:
    """
    Разбивает список на части указанного размера
    
    Args:
        lst: Исходный список
        chunk_size: Размер части
        
    Returns:
        List[List]: Список частей
        
    Examples:
        >>> chunk_list([1,2,3,4,5], 2)
        [[1,2], [3,4], [5]]
    """
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def parse_callback_data(callback_data: str, separator: str = '_') -> List[str]:
    """
    Парсит callback_data кнопки
    
    Args:
        callback_data: Данные кнопки
        separator: Разделитель
        
    Returns:
        List[str]: Список частей
        
    Examples:
        >>> parse_callback_data('action_request_12345')
        ['action', 'request', '12345']
    """
    return callback_data.split(separator)