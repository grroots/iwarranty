#!/bin/bash
# fix_handlers.sh
# Исправление bot/handlers/client_fsm.py и bot/handlers/service_center.py

echo "🔧 Исправление handlers для работы с новой структурой price_lists"
echo "===================================================================="
echo ""

# Проверка файлов
if [ ! -f "bot/handlers/client_fsm.py" ]; then
    echo "❌ Файл bot/handlers/client_fsm.py не найден!"
    exit 1
fi

if [ ! -f "bot/handlers/service_center.py" ]; then
    echo "❌ Файл bot/handlers/service_center.py не найден!"
    exit 1
fi

# Создание backup
echo "📦 Создание backup файлов..."
cp bot/handlers/client_fsm.py bot/handlers/client_fsm.py.backup
cp bot/handlers/service_center.py bot/handlers/service_center.py.backup
echo "✅ Backup создан"
echo ""

echo "🔄 Применение исправлений..."
echo ""

# ============================================================================
# ИСПРАВЛЕНИЕ #1: bot/handlers/client_fsm.py (строки 356-367)
# ============================================================================

echo "📝 Исправление #1: client_fsm.py - показ цен при выборе СЦ"

python3 << 'PYTHON_FIX_1'
with open('bot/handlers/client_fsm.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Находим строку с get_price_for_device (примерно строка 361)
for i, line in enumerate(lines):
    if 'price_info = db.get_price_for_device(sc_id, device_type)' in line:
        # Заменяем блок кода (строки 356-367)
        # Ищем начало блока (где sc_id = sc.get('center_id'))
        start_idx = i - 5  # Примерно 5 строк назад
        
        # Находим точное начало
        for j in range(i-10, i):
            if "sc_id = sc.get('center_id')" in lines[j]:
                start_idx = j
                break
        
        # Новый код
        new_code = """        sc_id = sc.get('center_id')
        sc_name = sc.get('name')
        sc_telegram_id = int(sc.get('telegram_id'))  # Получаем telegram_id
        
        # Получаем прайс-лист для этого типа устройства
        device_type = context.user_data['request_data'].get('device_type')
        prices = db.get_price_for_device(sc_telegram_id, device_type)  # Используем sc_telegram_id
        
        price_text = ""
        if prices:
            # Получаем минимальную цену из всех услуг
            try:
                min_price = min(int(p['price_min']) for p in prices)
                price_text = f" (от {min_price:,} AMD)"
            except (ValueError, KeyError):
                # Если ошибка парсинга цен, просто не показываем цену
                pass
        
"""
        
        # Заменяем строки start_idx до i+6 (включая price_text)
        end_idx = i + 6
        lines[start_idx:end_idx] = [new_code]
        
        print(f"   ✅ Заменён блок строк {start_idx+1}-{end_idx+1}")
        break

# Записываем обратно
with open('bot/handlers/client_fsm.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("   ✅ Файл client_fsm.py обновлён")
PYTHON_FIX_1

echo ""

# ============================================================================
# ИСПРАВЛЕНИЕ #2: bot/handlers/service_center.py (строка 179)
# ============================================================================

echo "📝 Исправление #2: service_center.py - команда /price_list"

python3 << 'PYTHON_FIX_2'
with open('bot/handlers/service_center.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Заменяем вызов метода
old_line = 'price_list = db.get_price_list(user_id)'
new_line = 'price_list = db.get_price_list(sc_telegram_id=user_id)'

if old_line in content:
    content = content.replace(old_line, new_line)
    print(f"   ✅ Заменена строка с get_price_list()")
else:
    print(f"   ⚠️  Строка не найдена, возможно уже исправлена")

with open('bot/handlers/service_center.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("   ✅ Файл service_center.py обновлён")
PYTHON_FIX_2

echo ""
echo "===================================================================="
echo "✅ ВСЕ ИСПРАВЛЕНИЯ ПРИМЕНЕНЫ!"
echo "===================================================================="
echo ""
echo "📝 Что было исправлено:"
echo ""
echo "   1. bot/handlers/client_fsm.py (строки 356-367):"
echo "      • Используется sc_telegram_id вместо sc_id"
echo "      • Метод get_price_for_device() возвращает список"
echo "      • Ищется минимальная цена из price_min"
echo ""
echo "   2. bot/handlers/service_center.py (строка 179):"
echo "      • Добавлен именованный параметр sc_telegram_id"
echo ""
echo "💾 Backup файлов:"
echo "   • bot/handlers/client_fsm.py.backup"
echo "   • bot/handlers/service_center.py.backup"
echo ""
echo "🧪 ТЕСТИРОВАНИЕ:"
echo ""
echo "   # Синтаксис Python"
echo "   python3 -m py_compile bot/handlers/client_fsm.py"
echo "   python3 -m py_compile bot/handlers/service_center.py"
echo ""
echo "   # Запуск бота"
echo "   python3 main.py"
echo ""
echo "🎯 ЧТО ПРОВЕРИТЬ В БОТЕ:"
echo "   1. Создайте новую заявку"
echo "   2. На шаге выбора СЦ должны показаться цены: '🏢 Fix Master (от 2,000 AMD)'"
echo "   3. От имени СЦ выполните /price_list - должен показаться список услуг"
echo ""
