"""
scripts/seed_service_centers.py

"""

import sys
import os
from pathlib import Path
from datetime import datetime

# Добавляем корневую директорию в путь для импортов
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from dotenv import load_dotenv
import logging
import gspread

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Загрузка переменных окружения
load_dotenv()

# Тестовые данные сервисных центров
SERVICE_CENTERS = [
    {
        'telegram_id': 987654321,
        'name': 'Fix Master',
        'phone': '+37412345678',
        'district': 'Kentron',
        'address': 'ул. Абовяна 10, оф. 15',
        'working_hours': 'Пн-Пт: 9:00-18:00, Сб: 10:00-15:00',
        'specializations': 'Smartphone,Laptop,Tablet',
        'monthly_limit': 50
    },
    {
        'telegram_id': 111222333,
        'name': 'iRepair Armenia',
        'phone': '+37498765432',
        'district': 'Ajapnyak',
        'address': 'ул. Маштоца 45, 3 этаж',
        'working_hours': 'Ежедневно: 10:00-20:00',
        'specializations': 'Smartphone,Tablet,Smartwatch',
        'monthly_limit': 0  # Тариф Commission
    },
    {
        'telegram_id': 444555666,
        'name': 'TechCare Premium',
        'phone': '+37477123456',
        'district': 'Kentron',
        'address': 'пр. Комитаса 23/1',
        'working_hours': 'Круглосуточно',
        'specializations': 'Smartphone,Laptop,Tablet,Desktop,Camera',
        'monthly_limit': 0  # Тариф Premium (безлимит)
    },
    {
        'telegram_id': 777888999,
        'name': 'SmartFix',
        'phone': '+37491234567',
        'district': 'Malatia',
        'address': 'ул. Ачарян 7',
        'working_hours': 'Пн-Сб: 9:00-19:00',
        'specializations': 'Smartphone,Laptop',
        'monthly_limit': 30
    },
    {
        'telegram_id': 222333444,
        'name': 'Express Repair',
        'phone': '+37493456789',
        'district': 'Arabkir',
        'address': 'ул. Паронян 28',
        'working_hours': 'Пн-Пт: 10:00-18:00',
        'specializations': 'Smartphone,Tablet,Laptop,Smartwatch',
        'monthly_limit': 0  # Тариф Commission
    }
]

# Тестовые прайс-листы
PRICE_LISTS_TEMPLATES = {
    'Smartphone': [
        {'service': 'Диагностика', 'min': 2000, 'max': 3000},
        {'service': 'Замена экрана', 'min': 15000, 'max': 35000},
        {'service': 'Замена батареи', 'min': 8000, 'max': 15000},
        {'service': 'Замена камеры', 'min': 10000, 'max': 20000},
        {'service': 'Ремонт разъема зарядки', 'min': 5000, 'max': 12000},
        {'service': 'Замена динамика', 'min': 6000, 'max': 10000},
        {'service': 'Ремонт кнопок', 'min': 4000, 'max': 8000},
    ],
    'Laptop': [
        {'service': 'Диагностика', 'min': 3000, 'max': 5000},
        {'service': 'Замена экрана', 'min': 25000, 'max': 80000},
        {'service': 'Замена клавиатуры', 'min': 10000, 'max': 25000},
        {'service': 'Чистка от пыли', 'min': 5000, 'max': 10000},
        {'service': 'Замена батареи', 'min': 15000, 'max': 40000},
        {'service': 'Ремонт разъема питания', 'min': 8000, 'max': 15000},
        {'service': 'Замена термопасты', 'min': 3000, 'max': 7000},
    ],
    'Tablet': [
        {'service': 'Диагностика', 'min': 2000, 'max': 4000},
        {'service': 'Замена экрана', 'min': 20000, 'max': 50000},
        {'service': 'Замена батареи', 'min': 10000, 'max': 20000},
        {'service': 'Ремонт разъема зарядки', 'min': 6000, 'max': 12000},
        {'service': 'Замена кнопок', 'min': 5000, 'max': 10000},
    ],
    'Smartwatch': [
        {'service': 'Диагностика', 'min': 1500, 'max': 3000},
        {'service': 'Замена экрана', 'min': 8000, 'max': 25000},
        {'service': 'Замена батареи', 'min': 5000, 'max': 12000},
        {'service': 'Ремонт корпуса', 'min': 6000, 'max': 15000},
    ],
    'Desktop': [
        {'service': 'Диагностика', 'min': 3000, 'max': 5000},
        {'service': 'Чистка от пыли', 'min': 4000, 'max': 8000},
        {'service': 'Замена термопасты', 'min': 3000, 'max': 6000},
        {'service': 'Ремонт блока питания', 'min': 10000, 'max': 25000},
    ],
    'Camera': [
        {'service': 'Диагностика', 'min': 3000, 'max': 5000},
        {'service': 'Чистка матрицы', 'min': 8000, 'max': 15000},
        {'service': 'Ремонт объектива', 'min': 15000, 'max': 50000},
    ]
}


def check_sheets(gc, spreadsheet_id):
    """Проверка существования необходимых листов"""
    logger.info("\n🔍 Проверка структуры Google Sheets...")
    
    try:
        spreadsheet = gc.open_by_key(spreadsheet_id)
        existing_sheets = [ws.title for ws in spreadsheet.worksheets()]
        
        logger.info(f"   Найдено листов: {len(existing_sheets)}")
        for sheet_name in existing_sheets:
            logger.info(f"   • {sheet_name}")
        
        required = ['service_centers', 'price_lists']
        missing = [s for s in required if s not in existing_sheets]
        
        if missing:
            logger.error(f"\n❌ Отсутствуют обязательные листы: {', '.join(missing)}")
            logger.error("   Пожалуйста, создайте эти листы в Google Sheets")
            return False, None
        
        logger.info(f"\n✅ Все необходимые листы существуют")
        return True, spreadsheet
        
    except Exception as e:
        logger.error(f"❌ Ошибка проверки листов: {e}")
        return False, None


def check_and_add_headers_if_needed(ws, expected_headers, sheet_name):
    """Проверка и добавление заголовков если лист пустой"""
    try:
        existing_headers = ws.row_values(1)
        
        if not existing_headers:
            logger.info(f"   📝 Лист {sheet_name} пустой, добавляем заголовки...")
            ws.update([expected_headers], 'A1')
            logger.info(f"   ✅ Заголовки добавлены: {expected_headers}")
            return True
        
        logger.info(f"   ℹ️  Найдены заголовки: {existing_headers}")
        logger.info(f"   ✅ Будем использовать существующую структуру")
        return True
            
    except Exception as e:
        logger.error(f"   ❌ Ошибка проверки заголовков: {e}")
        return False


def get_next_center_id(ws):
    """Получить следующий ID для сервисного центра"""
    try:
        ids = ws.col_values(1)[1:]  # Пропускаем заголовок
        if not ids or not any(ids):  # Проверяем что список не пустой и не все значения пустые
            return 1
        
        # Извлекаем номера из SC001, SC002, и т.д.
        nums = []
        for id_val in ids:
            if id_val and id_val.startswith('SC'):
                try:
                    num = int(id_val[2:])
                    nums.append(num)
                except ValueError:
                    continue
        
        return max(nums) + 1 if nums else 1
    except:
        return 1


def init_service_centers(spreadsheet):
    """Добавление сервисных центров в существующий лист"""
    logger.info("\n" + "=" * 60)
    logger.info("ДОБАВЛЕНИЕ СЕРВИСНЫХ ЦЕНТРОВ")
    logger.info("=" * 60)
    
    try:
        ws = spreadsheet.worksheet('service_centers')
    except:
        logger.error("❌ Не удалось открыть лист service_centers")
        return []
    
    # Заголовки для service_centers
    expected_headers = [
        'center_id', 'telegram_id', 'name', 'phone', 'district', 'address',
        'working_hours', 'specializations', 'is_active', 'is_approved',
        'monthly_limit', 'current_month_count', 'created_at', 'updated_at'
    ]
    
    # Проверка и добавление заголовков
    if not check_and_add_headers_if_needed(ws, expected_headers, 'service_centers'):
        return []
    
    created_centers = []
    next_id = get_next_center_id(ws)
    
    logger.info(f"\n📝 Начинаем добавление с ID: SC{next_id:03d}")
    
    for idx, sc_data in enumerate(SERVICE_CENTERS, 1):
        logger.info(f"\n[{idx}/{len(SERVICE_CENTERS)}] Добавление СЦ: {sc_data['name']}")
        
        try:
            center_id = f"SC{next_id:03d}"
            now = datetime.now().isoformat()
            
            row = [
                center_id,
                str(sc_data['telegram_id']),
                sc_data['name'],
                sc_data['phone'],
                sc_data['district'],
                sc_data['address'],
                sc_data['working_hours'],
                sc_data['specializations'],
                'TRUE',  # is_active
                'FALSE',  # is_approved
                str(sc_data['monthly_limit']),
                '0',  # current_month_count
                now,
                now
            ]
            
            ws.append_row(row)
            
            created_centers.append({
                'center_id': center_id,
                'telegram_id': sc_data['telegram_id'],
                'name': sc_data['name'],
                'district': sc_data['district'],
                'specializations': sc_data['specializations']
            })
            
            logger.info(f"✅ Добавлен: {center_id} - {sc_data['name']}")
            logger.info(f"   Район: {sc_data['district']}")
            logger.info(f"   Telegram ID: {sc_data['telegram_id']}")
            logger.info(f"   Лимит: {sc_data['monthly_limit'] if sc_data['monthly_limit'] > 0 else 'Безлимит'}")
            
            next_id += 1
                
        except Exception as e:
            logger.error(f"❌ Ошибка добавления СЦ: {e}")
    
    logger.info(f"\n{'=' * 60}")
    logger.info(f"Добавлено сервисных центров: {len(created_centers)}/{len(SERVICE_CENTERS)}")
    logger.info("=" * 60)
    
    return created_centers


def init_price_lists(spreadsheet, service_centers):
    """
    Добавление прайс-листов в существующий лист
    Использует ВАШУ структуру: sc_telegram_id, service_name, price_min, price_max, currency, created_at, updated_at
    """
    logger.info("\n" + "=" * 60)
    logger.info("ДОБАВЛЕНИЕ ПРАЙС-ЛИСТОВ")
    logger.info("=" * 60)
    
    try:
        ws = spreadsheet.worksheet('price_lists')
    except:
        logger.error("❌ Не удалось открыть лист price_lists")
        return
    
    # ВАШИ заголовки (как в таблице)
    expected_headers = [
        'sc_telegram_id', 'service_name', 'price_min', 'price_max', 
        'currency', 'created_at', 'updated_at'
    ]
    
    # Проверка и добавление заголовков
    if not check_and_add_headers_if_needed(ws, expected_headers, 'price_lists'):
        return
    
    total_items = 0
    
    for sc in service_centers:
        sc_name = sc['name']
        telegram_id = sc['telegram_id']
        specializations = sc.get('specializations', '').split(',')
        
        logger.info(f"\n📋 Добавление прайса для: {sc_name}")
        logger.info(f"   Telegram ID: {telegram_id}")
        logger.info(f"   Специализации: {', '.join(specializations)}")
        
        items_added = 0
        
        for device_type in specializations:
            device_type = device_type.strip()
            
            if device_type not in PRICE_LISTS_TEMPLATES:
                logger.warning(f"   ⚠️  Нет шаблона цен для: {device_type}")
                continue
            
            logger.info(f"   → {device_type}:")
            
            for service in PRICE_LISTS_TEMPLATES[device_type]:
                try:
                    now = datetime.now().isoformat()
                    
                    # Формируем название услуги с типом устройства
                    service_name = f"{device_type} - {service['service']}"
                    
                    # ВАША структура строки
                    row = [
                        str(telegram_id),      # sc_telegram_id
                        service_name,          # service_name
                        str(service['min']),   # price_min
                        str(service['max']),   # price_max
                        'AMD',                 # currency
                        now,                   # created_at
                        now                    # updated_at
                    ]
                    
                    ws.append_row(row)
                    items_added += 1
                    total_items += 1
                    
                    logger.info(f"      ✅ {service['service']}: {service['min']:,} - {service['max']:,} AMD")
                    
                except Exception as e:
                    logger.error(f"      ❌ Ошибка добавления услуги: {e}")
        
        logger.info(f"   Добавлено позиций: {items_added}")
    
    logger.info(f"\n{'=' * 60}")
    logger.info(f"Всего добавлено позиций в прайс-листы: {total_items}")
    logger.info("=" * 60)


def main():
    """Главная функция"""
    logger.info("\n" + "🚀 " + "=" * 56 + " 🚀")
    logger.info("   ЗАПОЛНЕНИЕ ДАННЫХ WARRANTY BOT MVP (v3)")
    logger.info("   Адаптировано под вашу структуру таблиц")
    logger.info("🚀 " + "=" * 56 + " 🚀\n")
    
    # Получение конфигурации
    spreadsheet_id = os.getenv('GOOGLE_SHEETS_SPREADSHEET_ID')
    credentials_path = os.getenv(
        'GOOGLE_SHEETS_CREDENTIALS_PATH',
        'credentials/google_sheets_service_account.json'
    )
    
    if not spreadsheet_id:
        logger.error("❌ GOOGLE_SHEETS_SPREADSHEET_ID не найден в .env")
        logger.error("   Создайте .env файл с переменными окружения")
        return
    
    if not os.path.exists(credentials_path):
        logger.error(f"❌ Файл credentials не найден: {credentials_path}")
        logger.error("   Поместите google_sheets_service_account.json в папку credentials/")
        return
    
    logger.info(f"📊 Google Sheets ID: {spreadsheet_id}")
    logger.info(f"🔑 Credentials: {credentials_path}")
    
    try:
        # Подключение к Google Sheets
        logger.info("\n🔌 Подключение к Google Sheets...")
        gc = gspread.service_account(filename=credentials_path)
        logger.info("✅ Подключение успешно")
        
        # Проверка листов
        success, spreadsheet = check_sheets(gc, spreadsheet_id)
        if not success:
            return
        
        # Добавление сервисных центров
        service_centers = init_service_centers(spreadsheet)
        
        if not service_centers:
            logger.error("\n❌ Не удалось добавить сервисные центры")
            return
        
        # Добавление прайс-листов
        init_price_lists(spreadsheet, service_centers)
        
        # Итоговая информация
        logger.info("\n" + "✅ " + "=" * 56 + " ✅")
        logger.info("   ЗАПОЛНЕНИЕ ЗАВЕРШЕНО УСПЕШНО!")
        logger.info("✅ " + "=" * 56 + " ✅\n")
        
        logger.info("📋 Результаты:")
        logger.info(f"   • Сервисных центров: {len(service_centers)}")
        logger.info(f"   • Районы: {', '.join(sorted(set(sc['district'] for sc in service_centers)))}")
        
        logger.info("\n📊 Структура price_lists:")
        logger.info("   • sc_telegram_id - ID сервисного центра")
        logger.info("   • service_name - Название услуги с типом устройства")
        logger.info("   • price_min / price_max - Диапазон цен")
        logger.info("   • currency - AMD")
        
        logger.info("\n📝 Следующие шаги:")
        logger.info("   1. Проверьте данные в Google Sheets")
        logger.info("   2. При необходимости отредактируйте цены вручную")
        logger.info("   3. Запустите бота: python main.py")
        logger.info("   4. Протестируйте создание заявки\n")
        
    except Exception as e:
        logger.error(f"\n❌ Критическая ошибка: {e}")
        import traceback
        logger.error(traceback.format_exc())


if __name__ == '__main__':
    main()