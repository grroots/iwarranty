import os
from pathlib import Path
from dotenv import load_dotenv

# Загрузка переменных окружения
load_dotenv()

# Базовые пути
BASE_DIR = Path(__file__).resolve().parent.parent
CREDENTIALS_DIR = BASE_DIR / "credentials"
LOGS_DIR = BASE_DIR / "logs"

# Создание директорий если не существуют
CREDENTIALS_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)


class Config:
    """Конфигурация бота"""
    
    # Telegram Bot
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    TELEGRAM_WEBHOOK_URL = os.getenv("TELEGRAM_WEBHOOK_URL")
    
    if not TELEGRAM_BOT_TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN не установлен в .env файле")
    
    # Google Sheets
    GOOGLE_SHEETS_SPREADSHEET_ID = os.getenv("GOOGLE_SHEETS_SPREADSHEET_ID")
    GOOGLE_SHEETS_CREDENTIALS_PATH = os.getenv(
        "GOOGLE_SHEETS_CREDENTIALS_PATH",
        str(CREDENTIALS_DIR / "google_sheets_service_account.json")
    )
    
    if not GOOGLE_SHEETS_SPREADSHEET_ID:
        raise ValueError("GOOGLE_SHEETS_SPREADSHEET_ID не установлен в .env файле")
    
    # Flask
    FLASK_SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "dev-secret-key-change-in-production")
    FLASK_ENV = os.getenv("FLASK_ENV", "development")
    FLASK_DEBUG = os.getenv("FLASK_DEBUG", "True").lower() == "true"
    
    # Языки
    DEFAULT_LANGUAGE = os.getenv("DEFAULT_LANGUAGE", "am")
    SUPPORTED_LANGUAGES = os.getenv("SUPPORTED_LANGUAGES", "am,ru,en").split(",")
    
    # Ограничения
    MAX_PHOTO_COUNT = int(os.getenv("MAX_PHOTO_COUNT", "3"))
    MAX_PRICE_LIST_ITEMS = int(os.getenv("MAX_PRICE_LIST_ITEMS", "50"))
    MAX_DESCRIPTION_LENGTH = 1000
    MAX_PHONE_NUMBER_LENGTH = 20
    
    # Админы
    ADMIN_TELEGRAM_IDS = [
        int(id.strip()) 
        for id in os.getenv("ADMIN_TELEGRAM_IDS", "").split(",") 
        if id.strip()
    ]
    
    # Логирование
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = os.getenv("LOG_FILE", "logs/bot.log")
    
    # Webhook (Production)
    WEBHOOK_HOST = os.getenv("WEBHOOK_HOST", "iwarranty.am")
    WEBHOOK_PORT = int(os.getenv("WEBHOOK_PORT", "443"))
    WEBHOOK_PATH = os.getenv("WEBHOOK_PATH", "/webhook")
    WEBHOOK_URL = f"https://{WEBHOOK_HOST}{WEBHOOK_PATH}"
    
    # Development
    DEV_POLLING = os.getenv("DEV_POLLING", "False").lower() == "true"
    
    # Районы Еревана (для выбора сервисного центра)
    YEREVAN_DISTRICTS = [
        "Ajapnyak", "Arabkir", "Avan", "Davtashen", "Erebuni",
        "Kanaker-Zeytun", "Kentron", "Malatia-Sebastia", "Nor Nork",
        "Nork-Marash", "Nubarashen", "Shengavit"
    ]
    
    # Статусы заявок
    class RequestStatus:
        NEW = "NEW"
        ACCEPTED = "ACCEPTED"
        DIAGNOSTICS = "DIAGNOSTICS"
        WAITING_APPROVAL = "WAITING_APPROVAL"
        IN_REPAIR = "IN_REPAIR"
        READY = "READY"
        COMPLETED = "COMPLETED"
        CANCELLED = "CANCELLED"
        REJECTED = "REJECTED"
        
        @classmethod
        def all(cls):
            return [
                cls.NEW, cls.ACCEPTED, cls.DIAGNOSTICS,
                cls.WAITING_APPROVAL, cls.IN_REPAIR, cls.READY,
                cls.COMPLETED, cls.CANCELLED, cls.REJECTED
            ]
    
    # Роли пользователей
    class UserRole:
        CLIENT = "CLIENT"
        SERVICE_CENTER = "SERVICE_CENTER"
        ADMIN = "ADMIN"
        
        @classmethod
        def all(cls):
            return [cls.CLIENT, cls.SERVICE_CENTER, cls.ADMIN]
    
    @classmethod
    def validate(cls):
        """Валидация конфигурации"""
        errors = []
        
        # Проверка обязательных параметров
        if not cls.TELEGRAM_BOT_TOKEN:
            errors.append("TELEGRAM_BOT_TOKEN не установлен")
        
        if not cls.GOOGLE_SHEETS_SPREADSHEET_ID:
            errors.append("GOOGLE_SHEETS_SPREADSHEET_ID не установлен")
        
        # Проверка существования файла credentials
        if not Path(cls.GOOGLE_SHEETS_CREDENTIALS_PATH).exists():
            errors.append(f"Файл credentials не найден: {cls.GOOGLE_SHEETS_CREDENTIALS_PATH}")
        
        # Проверка языков
        if cls.DEFAULT_LANGUAGE not in cls.SUPPORTED_LANGUAGES:
            errors.append(f"DEFAULT_LANGUAGE ({cls.DEFAULT_LANGUAGE}) не в списке SUPPORTED_LANGUAGES")
        
        if errors:
            raise ValueError(f"Ошибки конфигурации:\n" + "\n".join(f"- {e}" for e in errors))
        
        return True


# Валидация конфигурации при импорте
Config.validate()