# bot/main.py
"""
Главный файл запуска бота iWarranty
✅ ИСПРАВЛЕНО: Правильный порядок регистрации handlers
✅ ИСПРАВЛЕНО: Добавлен handler для back_to_requests
✅ ИСПРАВЛЕНО: Глобальные CallbackQueryHandlers ПЕРЕД ConversationHandlers
"""

import logging
from flask import Flask, request
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from bot.config import Config
from bot.error_handler import error_handler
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

# Глобальная переменная для БД (используется в Flask endpoints)
db = None

# Инициализация бота
application = Application.builder().token(Config.TELEGRAM_BOT_TOKEN).build()


async def post_init(application: Application) -> None:
    """
    Функция инициализации, вызывается после создания application
    Здесь инициализируем БД и сохраняем в bot_data
    """
    from bot import database_instance
    global db
    
    logger.info("Инициализация базы данных Google Sheets...")
    
    db = GoogleSheetsDB(
        credentials_path=Config.GOOGLE_SHEETS_CREDENTIALS_PATH,
        spreadsheet_id=Config.GOOGLE_SHEETS_SPREADSHEET_ID
    )

    database_instance.set_db(db)    
    
    # ✅ Сохраняем в bot_data для доступа из handlers
    application.bot_data['db'] = db
    
    logger.info("База данных успешно инициализирована и сохранена в bot_data")


def setup_handlers():
    """
    Настройка обработчиков бота
    ✅ ИСПРАВЛЕНО: Правильный порядок регистрации
    
    Порядок регистрации handlers:
    1. Обработчик ошибок (первым)
    2. Все CommandHandlers (команды)
    3. Глобальные CallbackQueryHandlers (callbacks вне FSM)
    4. ConversationHandlers (FSM)
    5. MessageHandler (text_handler) - последним
    """
    
    logger.info("Настройка обработчиков...")
    
    # Импортируем handlers
    from bot.handlers import common, client, service_center, admin, chat
    from bot.handlers import client_fsm, service_center_fsm
    
    # ============================================================
    # 1. ОБРАБОТЧИК ОШИБОК (должен быть ПЕРВЫМ)
    # ============================================================
    application.add_error_handler(error_handler)
    logger.info("✅ Зарегистрирован error_handler")
    
    # ============================================================
    # 2. COMMAND HANDLERS (все команды)
    # ============================================================
    
    # Общие команды
    application.add_handler(CommandHandler("start", common.start_command))
    application.add_handler(CommandHandler("help", common.help_command))
    application.add_handler(CommandHandler("language", common.language_command))
    
    # Команды клиента
    application.add_handler(CommandHandler("my_requests", client.my_requests_command))
    
    # Команды сервисного центра
    application.add_handler(CommandHandler("active_requests", service_center.active_requests_command))
    application.add_handler(CommandHandler("my_stats", service_center.stats_command))
    application.add_handler(CommandHandler("price_list", service_center.price_list_command))
    
    # Команды админа
    application.add_handler(CommandHandler("admin", admin.admin_menu_command))
    
    logger.info("✅ Зарегистрированы все CommandHandlers")
    
    # ============================================================
    # 3. ГЛОБАЛЬНЫЕ CALLBACK QUERY HANDLERS (вне FSM)
    # ============================================================
    # ⚠️ ВАЖНО: Эти handlers должны быть ПЕРЕД ConversationHandlers,
    # чтобы они могли перехватывать callbacks, не входящие в FSM
    
    # Общие callbacks (язык, регистрация)
    application.add_handler(CallbackQueryHandler(common.language_callback, pattern=r'^lang_'))
    application.add_handler(CallbackQueryHandler(common.registration_callback, pattern=r'^register_'))
    logger.info("✅ Зарегистрированы handlers для языка и регистрации")
    
    # Callbacks сервисного центра (вне FSM)
    application.add_handler(CallbackQueryHandler(service_center_fsm.accept_request, pattern=r'^accept_'))
    application.add_handler(CallbackQueryHandler(service_center_fsm.reject_request, pattern=r'^reject_'))
    application.add_handler(CallbackQueryHandler(service_center_fsm.view_request_details, pattern=r'^view_request_'))
    
    # ✅ НОВОЕ: Handler для кнопки "Назад" к списку заявок
    application.add_handler(CallbackQueryHandler(service_center.back_to_active_requests, pattern=r'^back_to_requests$'))
    
    logger.info("✅ Зарегистрированы handlers для СЦ (accept, reject, view, back)")
    
    # ============================================================
    # 4. CONVERSATION HANDLERS (FSM)
    # ============================================================
    # ⚠️ ВАЖНО: ConversationHandlers должны быть ПОСЛЕ глобальных CallbackQueryHandlers
    
    # FSM для создания заявки (клиент)
    application.add_handler(client_fsm.get_client_conversation_handler())
    logger.info("✅ Зарегистрирован FSM создания заявки (клиент)")
    
    # FSM для обновления статуса (сервисный центр)
    application.add_handler(service_center_fsm.get_update_status_handler())
    logger.info("✅ Зарегистрирован FSM обновления статуса (СЦ)")
    
    # ConversationHandler для чата
    application.add_handler(chat.get_chat_conversation_handler())
    logger.info("✅ Зарегистрирован FSM чата")
    
    # ============================================================
    # 5. MESSAGE HANDLER (text_handler) - ВСЕГДА ПОСЛЕДНИМ
    # ============================================================
    # ⚠️ ВАЖНО: MessageHandler должен быть последним, чтобы не перехватывать
    # сообщения, предназначенные для ConversationHandlers
    
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, common.text_handler))
    logger.info("✅ Зарегистрирован text_handler")
    
    # ============================================================
    # ЗАВЕРШЕНИЕ
    # ============================================================
    logger.info("=" * 60)
    logger.info("✅ ВСЕ ОБРАБОТЧИКИ УСПЕШНО НАСТРОЕНЫ")
    logger.info("=" * 60)
    logger.info("📊 Сводка:")
    logger.info("  • CommandHandlers: 10")
    logger.info("  • Global CallbackQueryHandlers: 6")
    logger.info("  • ConversationHandlers (FSM): 3")
    logger.info("  • MessageHandlers: 1")
    logger.info("  • Error Handlers: 1")
    logger.info("=" * 60)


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
    return {
        'status': 'healthy',
        'bot': 'running',
        'database': 'connected' if db else 'not initialized'
    }, 200


@app.route('/')
def index():
    """Главная страница"""
    return {
        'name': 'iWarranty Bot',
        'version': '1.0.0',
        'status': 'running',
        'mode': 'development' if Config.DEV_POLLING else 'production'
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
    logger.info("=" * 60)
    logger.info("🚀 Запуск iWarranty Bot...")
    logger.info(f"📦 Версия: 1.0.0 (MVP)")
    logger.info(f"⚙️  Режим: {'Development (Polling)' if Config.DEV_POLLING else 'Production (Webhook)'}")
    logger.info("=" * 60)
    
    # ✅ Настройка post_init для инициализации БД
    application.post_init = post_init
    
    # ✅ Настройка обработчиков
    setup_handlers()
    
    if Config.DEV_POLLING:
        # Режим разработки - polling
        logger.info("🔄 Запуск в режиме polling...")
        logger.info("✅ Бот готов к работе! Нажмите Ctrl+C для остановки.")
        application.run_polling(allowed_updates=Update.ALL_TYPES)
    else:
        # Production режим - webhook
        logger.info("🌐 Запуск в режиме webhook...")
        import asyncio
        asyncio.run(setup_webhook())
        
        # Запуск Flask
        logger.info(f"🚀 Запуск Flask сервера на порту 8000...")
        app.run(
            host='0.0.0.0',
            port=8000,
            debug=Config.FLASK_DEBUG
        )


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        logger.info("\n" + "=" * 60)
        logger.info("⛔ Бот остановлен пользователем")
        logger.info("=" * 60)
    except Exception as e:
        logger.critical(f"💥 Критическая ошибка при запуске бота: {e}")
        import traceback
        logger.critical(traceback.format_exc())