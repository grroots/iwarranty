"""
scripts/check_sheets_structure.py

Диагностический скрипт для проверки структуры ваших Google Sheets
Показывает текущие заголовки всех листов

Использование:
    python scripts/check_sheets_structure.py
"""

import sys
import os
from pathlib import Path

# Добавляем корневую директорию в путь
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from dotenv import load_dotenv
import logging
import gspread

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Загрузка переменных окружения
load_dotenv()


def main():
    """Главная функция"""
    logger.info("\n" + "🔍 " + "=" * 56 + " 🔍")
    logger.info("   ДИАГНОСТИКА СТРУКТУРЫ GOOGLE SHEETS")
    logger.info("🔍 " + "=" * 56 + " 🔍\n")
    
    # Получение конфигурации
    spreadsheet_id = os.getenv('GOOGLE_SHEETS_SPREADSHEET_ID')
    credentials_path = os.getenv(
        'GOOGLE_SHEETS_CREDENTIALS_PATH',
        'credentials/google_sheets_service_account.json'
    )
    
    if not spreadsheet_id:
        logger.error("❌ GOOGLE_SHEETS_SPREADSHEET_ID не найден в .env")
        return
    
    if not os.path.exists(credentials_path):
        logger.error(f"❌ Файл credentials не найден: {credentials_path}")
        return
    
    try:
        # Подключение к Google Sheets
        logger.info("🔌 Подключение к Google Sheets...")
        gc = gspread.service_account(filename=credentials_path)
        spreadsheet = gc.open_by_key(spreadsheet_id)
        logger.info(f"✅ Подключено к таблице: {spreadsheet.title}\n")
        
        # Получаем все листы
        worksheets = spreadsheet.worksheets()
        logger.info(f"📊 Найдено листов: {len(worksheets)}\n")
        logger.info("=" * 60)
        
        # Проверяем каждый лист
        for idx, ws in enumerate(worksheets, 1):
            logger.info(f"\n[{idx}/{len(worksheets)}] Лист: {ws.title}")
            logger.info("-" * 60)
            
            try:
                # Получаем заголовки (первая строка)
                headers = ws.row_values(1)
                
                if not headers:
                    logger.warning("   ⚠️  Лист пустой (нет заголовков)")
                    continue
                
                # Получаем количество строк с данными
                all_values = ws.get_all_values()
                data_rows = len(all_values) - 1  # минус заголовок
                
                logger.info(f"   Строк данных: {data_rows}")
                logger.info(f"   Колонок: {len(headers)}")
                logger.info("\n   Заголовки:")
                for i, header in enumerate(headers, 1):
                    logger.info(f"      {i}. {header}")
                
                # Если есть данные, показываем первую строку как пример
                if data_rows > 0:
                    logger.info("\n   Пример первой строки данных:")
                    first_row = all_values[1] if len(all_values) > 1 else []
                    for header, value in zip(headers, first_row):
                        display_value = value[:50] + "..." if len(value) > 50 else value
                        logger.info(f"      {header}: {display_value}")
                
            except Exception as e:
                logger.error(f"   ❌ Ошибка чтения листа: {e}")
        
        logger.info("\n" + "=" * 60)
        
        # Специальная проверка для service_centers и price_lists
        logger.info("\n📋 РЕКОМЕНДАЦИИ ДЛЯ СКРИПТА:\n")
        
        try:
            sc_ws = spreadsheet.worksheet('service_centers')
            sc_headers = sc_ws.row_values(1)
            
            if not sc_headers:
                logger.info("✅ service_centers: Лист пустой")
                logger.info("   → Используйте любую версию скрипта (v1, v2, v3)")
            else:
                logger.info(f"✅ service_centers: Найдены заголовки")
                logger.info(f"   Структура: {sc_headers}")
                
                # Проверяем стандартную структуру
                expected = ['center_id', 'telegram_id', 'name', 'phone', 'district']
                if all(h in sc_headers for h in expected[:3]):
                    logger.info("   → Стандартная структура ✅")
                else:
                    logger.info("   → Нестандартная структура ⚠️")
        except:
            logger.warning("⚠️  service_centers: Лист не найден")
            logger.info("   → Создайте лист или используйте v1")
        
        try:
            pl_ws = spreadsheet.worksheet('price_lists')
            pl_headers = pl_ws.row_values(1)
            
            if not pl_headers:
                logger.info("\n✅ price_lists: Лист пустой")
                logger.info("   → Используйте v3 (с вашей структурой)")
            else:
                logger.info(f"\n✅ price_lists: Найдены заголовки")
                logger.info(f"   Структура: {pl_headers}")
                
                # Определяем версию скрипта
                if 'sc_telegram_id' in pl_headers:
                    logger.info("   → Ваша структура (sc_telegram_id) ✅")
                    logger.info("   → ИСПОЛЬЗУЙТЕ: seed_service_centers_v3.py")
                elif 'price_id' in pl_headers:
                    logger.info("   → Стандартная структура (price_id)")
                    logger.info("   → ИСПОЛЬЗУЙТЕ: seed_service_centers_v2.py")
                else:
                    logger.info("   → Нестандартная структура ⚠️")
                    logger.info("   → СОЗДАЙТЕ: Адаптированную версию")
        except:
            logger.warning("\n⚠️  price_lists: Лист не найден")
            logger.info("   → Создайте лист или используйте v1")
        
        logger.info("\n" + "✅ " + "=" * 56 + " ✅")
        logger.info("   ДИАГНОСТИКА ЗАВЕРШЕНА")
        logger.info("✅ " + "=" * 56 + " ✅\n")
        
    except Exception as e:
        logger.error(f"\n❌ Критическая ошибка: {e}")
        import traceback
        logger.error(traceback.format_exc())


if __name__ == '__main__':
    main()
