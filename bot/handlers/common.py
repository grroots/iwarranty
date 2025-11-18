# bot/handlers/common.py
"""
Общие обработчики команд
✅ ИСПРАВЛЕНО: Использование context.bot_data['db']
✅ ИСПРАВЛЕНО: Правильный вызов start_request вместо new_request_start
"""

import logging
from telegram import Update
from telegram.ext import ContextTypes
from bot import database_instance
from bot.config import Config
from bot.keyboards import get_language_keyboard, get_registration_type_keyboard, get_main_menu_keyboard
from bot.messages import get_messages

logger = logging.getLogger(__name__)


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    # ✅ Получаем db из context.bot_data
    db = context.bot_data.get('db')
    
    if not db:
        logger.error("База данных не инициализирована")
        await update.message.reply_text("❌ Ошибка инициализации. Попробуйте позже.")
        return
    
    user_id = update.effective_user.id
    
    try:
        # Проверяем, зарегистрирован ли пользователь
        user = db.get_user(user_id)
        
        if user:
            # Пользователь уже зарегистрирован
            lang = user.get('language', Config.DEFAULT_LANGUAGE)
            msg = get_messages(lang)
            
            keyboard = get_main_menu_keyboard(user['role'], lang)
            
            await update.message.reply_text(
                msg.WELCOME,
                reply_markup=keyboard
            )
        else:
            # Новый пользователь - начинаем регистрацию
            await update.message.reply_text(
                "🌐 Ընտրեք լեզու / Выберите язык / Choose language",
                reply_markup=get_language_keyboard()
            )
    
    except Exception as e:
        logger.error(f"Ошибка в start_command: {e}")
        await update.message.reply_text(
            "❌ Произошла ошибка. Попробуйте позже."
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help"""
    db = context.bot_data.get('db')
    
    if not db:
        logger.error("База данных не инициализирована")
        await update.message.reply_text("❌ Ошибка инициализации. Попробуйте позже.")
        return
    
    user_id = update.effective_user.id
    
    try:
        user = db.get_user(user_id)
        
        if not user:
            await update.message.reply_text(
                "❌ Вы не зарегистрированы. Нажмите /start для регистрации."
            )
            return
        
        lang = user.get('language', Config.DEFAULT_LANGUAGE)
        msg = get_messages(lang)
        
        # Выбираем справку в зависимости от роли
        if user['role'] == Config.UserRole.CLIENT:
            help_text = msg.HELP_CLIENT
        elif user['role'] == Config.UserRole.SERVICE_CENTER:
            help_text = msg.HELP_SERVICE_CENTER
        else:
            help_text = msg.HELP_CLIENT
        
        await update.message.reply_text(
            help_text
        )
    
    except Exception as e:
        logger.error(f"Ошибка в help_command: {e}")


async def language_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /language"""
    db = context.bot_data.get('db')
    
    if not db:
        logger.error("База данных не инициализирована")
        await update.message.reply_text("❌ Ошибка инициализации. Попробуйте позже.")
        return
    
    user_id = update.effective_user.id
    
    try:
        user = db.get_user(user_id)
        
        if not user:
            await update.message.reply_text(
                "❌ Вы не зарегистрированы. Нажмите /start"
            )
            return
        
        lang = user.get('language', Config.DEFAULT_LANGUAGE)
        msg = get_messages(lang)
        
        await update.message.reply_text(
            msg.CHOOSE_LANGUAGE,
            reply_markup=get_language_keyboard()
        )
    
    except Exception as e:
        logger.error(f"Ошибка в language_command: {e}")


async def language_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик выбора языка"""
    db = context.bot_data.get('db')
    
    if not db:
        logger.error("База данных не инициализирована")
        return
    
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    language = query.data.split('_')[1]  # lang_am -> am
    
    try:
        user = db.get_user(user_id)
        
        if user:
            # Обновляем язык существующего пользователя
            db.update_user(user_id, language=language)
            
            msg = get_messages(language)
            keyboard = get_main_menu_keyboard(user['role'], language)
            
            await query.edit_message_text(
                msg.LANGUAGE_CHANGED,
                reply_markup=None
            )
            
            await context.bot.send_message(
                chat_id=user_id,
                text=msg.WELCOME,
                reply_markup=keyboard
            )
        else:
            # Новый пользователь - сохраняем язык и переходим к выбору роли
            context.user_data['language'] = language
            
            msg = get_messages(language)
            
            await query.edit_message_text(
                msg.REGISTRATION_START,
                reply_markup=get_registration_type_keyboard(language)
            )
    
    except Exception as e:
        logger.error(f"Ошибка в language_callback: {e}")


async def registration_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик выбора типа регистрации"""
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    role = query.data.split('_')[1]  # register_client -> client
    
    # Преобразуем в константу роли
    if role == 'client':
        role = Config.UserRole.CLIENT
    elif role == 'sc':
        role = Config.UserRole.SERVICE_CENTER
    
    try:
        language = context.user_data.get('language', Config.DEFAULT_LANGUAGE)
        msg = get_messages(language)
        
        # Сохраняем роль во временных данных
        context.user_data['role'] = role
        context.user_data['registration_step'] = 'name'
        
        await query.edit_message_text(
            msg.REGISTRATION_NAME,
            reply_markup=None
        )
    
    except Exception as e:
        logger.error(f"Ошибка в registration_callback: {e}")


async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик текстовых сообщений"""
    db = context.bot_data.get('db')
    
    if not db:
        logger.error("База данных не инициализирована")
        await update.message.reply_text("❌ Ошибка инициализации. Попробуйте позже.")
        return
    
    user_id = update.effective_user.id
    text = update.message.text
    
    try:
        user = db.get_user(user_id)
        
        # Если пользователь не зарегистрирован, обрабатываем регистрацию
        if not user and 'registration_step' in context.user_data:
            await handle_registration(update, context)
            return
        
        if not user:
            await update.message.reply_text(
                "❌ Вы не зарегистрированы. Нажмите /start"
            )
            return
        
        lang = user.get('language', Config.DEFAULT_LANGUAGE)
        msg = get_messages(lang)
        
        # Обрабатываем кнопки главного меню
        if text == msg.BTN_NEW_REQUEST:
            # ✅ ИСПРАВЛЕНО: Правильный импорт и вызов функции start_request
            from bot.handlers.client_fsm import start_request
            await start_request(update, context)
        
        elif text == msg.BTN_MY_REQUESTS:
            from bot.handlers.client import my_requests_command
            await my_requests_command(update, context)
        
        elif text == msg.BTN_FIND_SERVICE:
            from bot.handlers.client_fsm import find_service_start
            await find_service_start(update, context)
        
        elif text == msg.BTN_ACTIVE_REQUESTS:
            from bot.handlers.service_center import active_requests_command
            await active_requests_command(update, context)
        
        elif text == msg.BTN_MY_STATS:
            from bot.handlers.service_center import stats_command
            await stats_command(update, context)
        
        elif text == msg.BTN_PRICE_LIST:
            from bot.handlers.service_center import price_list_command
            await price_list_command(update, context)
        
        else:
            await update.message.reply_text(msg.UNKNOWN_COMMAND)
    
    except Exception as e:
        logger.error(f"Ошибка в text_handler: {e}")


async def handle_registration(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка процесса регистрации"""
    db = context.bot_data.get('db')
    
    if not db:
        logger.error("База данных не инициализирована")
        await update.message.reply_text("❌ Ошибка инициализации. Попробуйте позже.")
        return
    
    user_id = update.effective_user.id
    text = update.message.text
    step = context.user_data.get('registration_step')
    language = context.user_data.get('language', Config.DEFAULT_LANGUAGE)
    msg = get_messages(language)
    
    try:
        if step == 'name':
            # Сохраняем имя
            from bot.validators import validate_name
            is_valid, error = validate_name(text)
            
            if not is_valid:
                await update.message.reply_text(f"❌ {error}\n\n{msg.REGISTRATION_NAME}")
                return
            
            context.user_data['name'] = text
            context.user_data['registration_step'] = 'phone'
            
            await update.message.reply_text(msg.REGISTRATION_PHONE)
        
        elif step == 'phone':
            # Сохраняем телефон и завершаем регистрацию
            from bot.validators import validate_phone_number
            is_valid, result = validate_phone_number(text)
            
            if not is_valid:
                await update.message.reply_text(f"{msg.INVALID_PHONE}\n\n{msg.REGISTRATION_PHONE}")
                return
            
            # Создаем пользователя в БД
            name = context.user_data['name']
            role = context.user_data['role']
            phone = result
            
            success = db.create_user(
                telegram_id=user_id,
                role=role,
                name=name,
                phone=phone,
                language=language
            )
            
            if success:
                # Очищаем временные данные
                context.user_data.clear()
                
                # Отправляем подтверждение
                if role == Config.UserRole.CLIENT:
                    await update.message.reply_text(
                        msg.REGISTRATION_COMPLETE_CLIENT,
                        reply_markup=get_main_menu_keyboard(role, language)
                    )
                else:
                    await update.message.reply_text(
                        msg.REGISTRATION_COMPLETE_SC,
                        reply_markup=get_main_menu_keyboard(role, language)
                    )
                
                logger.info(f"Зарегистрирован новый пользователь: {user_id}, роль: {role}")
            else:
                await update.message.reply_text(msg.SOMETHING_WENT_WRONG)
    
    except Exception as e:
        logger.error(f"Ошибка в handle_registration: {e}")
        await update.message.reply_text(msg.SOMETHING_WENT_WRONG)
