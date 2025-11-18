"""
bot/validators.py
Валидация пользовательского ввода
"""

import re
import phonenumbers
from typing import Tuple, Optional
from bot.config import Config


def validate_phone_number(phone: str) -> Tuple[bool, Optional[str]]:
    """
    Валидация номера телефона
    
    Args:
        phone: Номер телефона
        
    Returns:
        (is_valid, formatted_phone or error_message)
    """
    try:
        # Удаляем пробелы и дефисы
        phone = phone.strip().replace(' ', '').replace('-', '')
        
        # Проверяем длину
        if len(phone) > Config.MAX_PHONE_NUMBER_LENGTH:
            return False, "Номер телефона слишком длинный"
        
        # Парсим номер
        parsed = phonenumbers.parse(phone, "AM")
        
        # Проверяем валидность
        if not phonenumbers.is_valid_number(parsed):
            return False, "Невалидный номер телефона"
        
        # Форматируем в международный формат
        formatted = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
        
        return True, formatted
        
    except phonenumbers.NumberParseException:
        return False, "Неверный формат номера телефона. Используйте формат: +374XXXXXXXX"


def validate_description(description: str) -> Tuple[bool, Optional[str]]:
    """
    Валидация описания проблемы
    
    Args:
        description: Текст описания
        
    Returns:
        (is_valid, error_message)
    """
    description = description.strip()
    
    if not description:
        return False, "Описание не может быть пустым"
    
    if len(description) < 10:
        return False, "Описание слишком короткое (минимум 10 символов)"
    
    if len(description) > Config.MAX_DESCRIPTION_LENGTH:
        return False, f"Описание слишком длинное (максимум {Config.MAX_DESCRIPTION_LENGTH} символов)"
    
    return True, None


def validate_device_brand(brand: str) -> Tuple[bool, Optional[str]]:
    """
    Валидация бренда устройства
    
    Args:
        brand: Название бренда
        
    Returns:
        (is_valid, error_message)
    """
    brand = brand.strip()
    
    if not brand:
        return False, "Бренд не может быть пустым"
    
    if len(brand) < 2:
        return False, "Название бренда слишком короткое"
    
    if len(brand) > 50:
        return False, "Название бренда слишком длинное"
    
    # Проверяем, что содержит буквы
    if not re.search(r'[a-zA-Zա-ևԱ-Ֆ]', brand):
        return False, "Название бренда должно содержать буквы"
    
    return True, None


def validate_device_model(model: str) -> Tuple[bool, Optional[str]]:
    """
    Валидация модели устройства
    
    Args:
        model: Название модели
        
    Returns:
        (is_valid, error_message)
    """
    model = model.strip()
    
    if not model:
        return False, "Модель не может быть пустой"
    
    if len(model) < 2:
        return False, "Название модели слишком короткое"
    
    if len(model) > 100:
        return False, "Название модели слишком длинное"
    
    return True, None


def validate_price(price_str: str) -> Tuple[bool, Optional[Tuple[float, float]], Optional[str]]:
    """
    Валидация цены (может быть диапазон или фиксированная)
    
    Args:
        price_str: Строка с ценой
        
    Returns:
        (is_valid, (min_price, max_price), error_message)
    """
    price_str = price_str.strip()
    
    # Удаляем валюту если есть
    price_str = re.sub(r'(?i)(amd|драм|դրամ)', '', price_str).strip()
    
    # Проверяем диапазон (5000-15000 или 5000 - 15000)
    range_match = re.match(r'^(\d+)\s*-\s*(\d+)$', price_str)
    if range_match:
        min_price = float(range_match.group(1))
        max_price = float(range_match.group(2))
        
        if min_price <= 0:
            return False, None, "Цена должна быть больше 0"
        
        if min_price > max_price:
            return False, None, "Минимальная цена не может быть больше максимальной"
        
        return True, (min_price, max_price), None
    
    # Проверяем фиксированную цену
    fixed_match = re.match(r'^(\d+)$', price_str)
    if fixed_match:
        price = float(fixed_match.group(1))
        
        if price <= 0:
            return False, None, "Цена должна быть больше 0"
        
        return True, (price, price), None
    
    return False, None, "Неверный формат цены. Используйте: 10000 или 5000-15000"


def validate_service_name(service_name: str) -> Tuple[bool, Optional[str]]:
    """
    Валидация названия услуги
    
    Args:
        service_name: Название услуги
        
    Returns:
        (is_valid, error_message)
    """
    service_name = service_name.strip()
    
    if not service_name:
        return False, "Название услуги не может быть пустым"
    
    if len(service_name) < 3:
        return False, "Название услуги слишком короткое (минимум 3 символа)"
    
    if len(service_name) > 200:
        return False, "Название услуги слишком длинное (максимум 200 символов)"
    
    return True, None


def validate_name(name: str) -> Tuple[bool, Optional[str]]:
    """
    Валидация имени пользователя
    
    Args:
        name: Имя пользователя
        
    Returns:
        (is_valid, error_message)
    """
    name = name.strip()
    
    if not name:
        return False, "Имя не может быть пустым"
    
    if len(name) < 2:
        return False, "Имя слишком короткое"
    
    if len(name) > 100:
        return False, "Имя слишком длинное"
    
    # Проверяем, что содержит только буквы, пробелы и дефисы
    if not re.match(r'^[a-zA-Zա-ևԱ-Ֆ\s\-]+$', name):
        return False, "Имя должно содержать только буквы, пробелы и дефисы"
    
    return True, None


def validate_district(district: str) -> Tuple[bool, Optional[str]]:
    """
    Валидация района Еревана
    
    Args:
        district: Название района
        
    Returns:
        (is_valid, error_message)
    """
    valid_districts = [
        "Ajapnyak", "Arabkir", "Avan", "Davtashen", "Erebuni",
        "Kanaker-Zeytun", "Kentron", "Malatia-Sebastia", "Nor Nork",
        "Nork-Marash", "Nubarashen", "Shengavit"
    ]
    
    if district not in valid_districts:
        return False, f"Неверный район. Выберите из списка: {', '.join(valid_districts)}"
    
    return True, None


def sanitize_text(text: str) -> str:
    """
    Очистка текста от опасных символов
    
    Args:
        text: Исходный текст
        
    Returns:
        Очищенный текст
    """
    # Удаляем HTML теги
    text = re.sub(r'<[^>]+>', '', text)
    
    # Удаляем множественные пробелы
    text = re.sub(r'\s+', ' ', text)
    
    # Убираем пробелы в начале и конце
    text = text.strip()
    
    return text


def validate_telegram_id(telegram_id: int) -> Tuple[bool, Optional[str]]:
    """
    Валидация Telegram ID
    
    Args:
        telegram_id: ID пользователя в Telegram
        
    Returns:
        (is_valid, error_message)
    """
    if not isinstance(telegram_id, int):
        return False, "Telegram ID должен быть числом"
    
    if telegram_id <= 0:
        return False, "Telegram ID должен быть положительным числом"
    
    # Telegram IDs обычно меньше 10^10
    if telegram_id > 10**10:
        return False, "Неверный Telegram ID"
    
    return True, None


def validate_photo_count(count: int) -> Tuple[bool, Optional[str]]:
    """
    Валидация количества фотографий
    
    Args:
        count: Количество фотографий
        
    Returns:
        (is_valid, error_message)
    """
    if count < 0:
        return False, "Количество фотографий не может быть отрицательным"
    
    if count > Config.MAX_PHOTO_COUNT:
        return False, f"Максимум {Config.MAX_PHOTO_COUNT} фотографии"
    
    return True, None


def is_valid_request_id(request_id: str) -> bool:
    """
    Проверка формата ID заявки
    
    Args:
        request_id: ID заявки
        
    Returns:
        True если формат корректен
    """
    return bool(re.match(r'^REQ-\d{4}$', request_id))


def normalize_phone_display(phone: str) -> str:
    """
    Форматирование номера телефона для отображения
    
    Args:
        phone: Номер в формате E164
        
    Returns:
        Отформатированный номер
    """
    try:
        parsed = phonenumbers.parse(phone, None)
        return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.INTERNATIONAL)
    except:
        return phone
    
def validate_product_name(product_name: str) -> tuple[bool, str]:
    """Валидация названия продукта"""
    product_name = product_name.strip()
    
    if len(product_name) < 3:
        return False, "Название слишком короткое (минимум 3 символа)"
    
    if len(product_name) > 100:
        return False, "Название слишком длинное (максимум 100 символов)"
    
    return True, ""