from . import am, ru, en

# Словарь языков
LANGUAGES = {
    'am': am,
    'ru': ru,
    'en': en
}

def get_messages(language='am'):
    """Получить модуль сообщений для языка"""
    return LANGUAGES.get(language, am)