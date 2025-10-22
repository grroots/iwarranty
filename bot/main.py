import logging
from flask import Flask, request
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters
from bot.config import Config
from bot.handlers import common, client, service_center, admin
from database import GoogleSheetsDB

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=getattr(logging, Config.LOG_LEVEL),
    handlers=[
        logging.FileHandler(Config.LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Инициализация Flask
app = Flask(__name__)
app.config['SECRET_KEY'] = Config.FLASK_SECRET_KEY

# Инициализация базы данных
db = GoogleSheetsDB(
    credentials_path=Config.GOOGLE_SHEETS_CREDENTIALS_PATH,
    spreadsheet_id=Config.GOOGLE_SHEETS_SPREADSHEET_ID
)

# Инициализация бота
application = Application.builder().token(Config.TELEGRAM_BOT_TOKEN).build()


def setup_handlers():
    """Настройка обработчиков бота"""
    
    # Общие команды
    application.add_handler(CommandHandler("start", common.start_command))
    application.add_handler(CommandHandler("help", common.help_command))
    application.add_handler(CommandHandler("language", common.language_command))
    
    # Команды клиента
    application.add_handler(CommandHandler("new_request", client.new_request_command))
    application.add_handler(CommandHandler("my_requests", client.my_requests_command))
    application.add_handler(CommandHandler("find_service", client.find_service_command))
    
    # Команды сервисного центра
    application.add_handler(CommandHandler("active_requests", service_center.active_requests_command))
    application.add_handler(CommandHandler("my_stats", service_center.stats_command))
    application.add_handler(CommandHandler("price_list", service_center.price_list_command))
    
    # Команды админа
    application.add_handler(CommandHandler("admin", admin.admin_menu_command))
    
    # Обработчики callback запросов
    application.add_handler(CallbackQueryHandler(common.language_callback, pattern=r'^lang_'))
    application.add_handler(CallbackQueryHandler(common.registration_callback, pattern=r'^register_'))
    application.add_handler(CallbackQueryHandler(client.client_callbacks))
    application.add_handler(CallbackQueryHandler(service_center.sc_callbacks))
    
    # Обработчик текстовых сообщений
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, common.text_handler))
    
    # Обработчик фотографий
    application.add_handler(MessageHandler(filters.PHOTO, client.photo_handler))
    
    logger.info("Обработчики настроены")


@app.route('/webhook', methods=['POST'])
def webhook():
    """Обработка webhook от Telegram"""
    try:
        update = Update.de_json(request.get_json(force=True), application.bot)
        application.update_queue.put(update)
        return 'OK'
    except Exception as e:
        logger.error(f"Ошибка обработки webhook: {e}")
        return 'Error', 500


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return {'status': 'healthy', 'bot': 'running'}, 200


@app.route('/')
def index():
    """Главная страница"""
    return {
        'name': 'iWarranty Bot',
        'version': '1.0.0',
        'status': 'running'
    }


async def setup_webhook():
    """Установка webhook"""
    try:
        await application.bot.set_webhook(
            url=Config.WEBHOOK_URL,
            drop_pending_updates=True
        )
        logger.info(f"Webhook установлен: {Config.WEBHOOK_URL}")
    except Exception as e:
        logger.error(f"Ошибка установки webhook: {e}")
        raise


def main():
    """Главная функция запуска бота"""
    logger.info("Запуск iWarranty Bot...")
    logger.info(f"Режим: {'Development (Polling)' if Config.DEV_POLLING else 'Production (Webhook)'}")
    
    # Настройка обработчиков
    setup_handlers()
    
    if Config.DEV_POLLING:
        # Режим разработки - polling
        logger.info("Запуск в режиме polling...")
        application.run_polling(allowed_updates=Update.ALL_TYPES)
    else:
        # Production режим - webhook
        logger.info("Запуск в режиме webhook...")
        import asyncio
        asyncio.run(setup_webhook())
        
        # Запуск Flask
        app.run(
            host='0.0.0.0',
            port=8000,
            debug=Config.FLASK_DEBUG
        )


if __name__ == '__main__':
    main()