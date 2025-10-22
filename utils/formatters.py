# ========================================
# utils/formatters.py
# ========================================
"""
Форматирование данных для отображения
"""

from datetime import datetime
from typing import Optional
import pytz


def format_phone(phone: str) -> str:
    """
    Форматирует номер телефона в читаемый вид
    
    Args:
        phone: Номер телефона
        
    Returns:
        str: Отформатированный номер
        
    Examples:
        >>> format_phone('+37412345678')
        '+374 12 34-56-78'
        >>> format_phone('37491234567')
        '+374 91 23-45-67'
    """
    # Убираем все нечисловые символы кроме +
    cleaned = ''.join(c for c in phone if c.isdigit() or c == '+')
    
    # Добавляем + если нужно
    if not cleaned.startswith('+'):
        cleaned = '+' + cleaned
    
    # Форматируем для армянских номеров
    if cleaned.startswith('+374') and len(cleaned) == 12:
        return f"+374 {cleaned[4:6]} {cleaned[6:8]}-{cleaned[8:10]}-{cleaned[10:12]}"
    
    return cleaned


def format_price(price: int, currency: str = 'AMD') -> str:
    """
    Форматирует цену с разделителями тысяч
    
    Args:
        price: Цена в числовом виде
        currency: Валюта
        
    Returns:
        str: Отформатированная цена
        
    Examples:
        >>> format_price(50000)
        '50,000 AMD'
        >>> format_price(1500000, 'AMD')
        '1,500,000 AMD'
    """
    formatted = f"{price:,}".replace(',', ' ')
    return f"{formatted} {currency}"


def format_date(
    date_str: Optional[str] = None,
    date_format: str = '%d.%m.%Y %H:%M',
    timezone: str = 'Asia/Yerevan'
) -> str:
    """
    Форматирует дату/время с учетом временной зоны
    
    Args:
        date_str: Строка с датой ISO формата (если None - текущее время)
        date_format: Формат вывода даты
        timezone: Временная зона
        
    Returns:
        str: Отформатированная дата
        
    Examples:
        >>> format_date()
        '11.10.2025 14:30'
    """
    tz = pytz.timezone(timezone)
    
    if date_str:
        try:
            dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            dt = dt.astimezone(tz)
        except (ValueError, AttributeError):
            dt = datetime.now(tz)
    else:
        dt = datetime.now(tz)
    
    return dt.strftime(date_format)


def format_district(district: str, lang: str = 'am') -> str:
    """
    Форматирует название района на нужном языке
    
    Args:
        district: Код района
        lang: Язык
        
    Returns:
        str: Название района на нужном языке
    """
    districts = {
        'kentron': {
            'ru': 'Кентрон',
            'am': 'Կենտրոն',
            'en': 'Kentron'
        },
        'arabkir': {
            'ru': 'Арабкир',
            'am': 'Արաբկիր',
            'en': 'Arabkir'
        },
        'shengavit': {
            'ru': 'Шенгавит',
            'am': 'Շենգավիթ',
            'en': 'Shengavit'
        },
        'malatia': {
            'ru': 'Малатия-Себастия',
            'am': 'Մալաթիա-Սեբաստիա',
            'en': 'Malatia-Sebastia'
        },
        'ajapnyak': {
            'ru': 'Аджапняк',
            'am': 'Աջափնյակ',
            'en': 'Ajapnyak'
        },
        'davtashen': {
            'ru': 'Давташен',
            'am': 'Դավթաշեն',
            'en': 'Davtashen'
        },
        'kanaker': {
            'ru': 'Канакер-Зейтун',
            'am': 'Քանաքեռ-Զեյթուն',
            'en': 'Kanaker-Zeytun'
        },
        'nork': {
            'ru': 'Норк-Мараш',
            'am': 'Նորք-Մարաշ',
            'en': 'Nork-Marash'
        },
        'nubarashen': {
            'ru': 'Нубарашен',
            'am': 'Նուբարաշեն',
            'en': 'Nubarashen'
        },
        'erebuni': {
            'ru': 'Эребуни',
            'am': 'Էրեբունի',
            'en': 'Erebuni'
        },
        'avan': {
            'ru': 'Аван',
            'am': 'Ավան',
            'en': 'Avan'
        },
        'nor_nork': {
            'ru': 'Нор Норк',
            'am': 'Նոր Նորք',
            'en': 'Nor Nork'
        }
    }
    
    return districts.get(district.lower(), {}).get(lang, district)


def format_status(status: str, lang: str = 'am') -> str:
    """
    Форматирует статус заявки на нужном языке
    
    Args:
        status: Статус заявки
        lang: Язык
        
    Returns:
        str: Статус на нужном языке
    """
    statuses = {
        'new': {
            'ru': '🆕 Новая',
            'am': '🆕 Նոր',
            'en': '🆕 New'
        },
        'in_progress': {
            'ru': '⏳ В обработке',
            'am': '⏳ Մշակման մեջ',
            'en': '⏳ In Progress'
        },
        'waiting_client': {
            'ru': '⏸️ Ожидает клиента',
            'am': '⏸️ Սպասում է հաճախորդին',
            'en': '⏸️ Waiting for Client'
        },
        'completed': {
            'ru': '✅ Завершена',
            'am': '✅ Ավարտված',
            'en': '✅ Completed'
        },
        'rejected': {
            'ru': '❌ Отклонена',
            'am': '❌ Մերժված',
            'en': '❌ Rejected'
        }
    }
    
    return statuses.get(status.lower(), {}).get(lang, status)