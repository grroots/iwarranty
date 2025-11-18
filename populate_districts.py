#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/populate_districts.py

Скрипт для автоматического заполнения таблицы Districts в Google Sheets
12 районов Еревана с мультиязычными названиями
"""

import gspread
from google.oauth2.service_account import Credentials
import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# 📍 Данные районов Еревана (12 штук)
DISTRICTS = [
    ['D001', 'Кентрон', 'Կենտրոն', 'Kentron', 'TRUE'],
    ['D002', 'Аджапняк', 'Աջափնյակ', 'Ajapnyak', 'TRUE'],
    ['D003', 'Малатия-Себастия', 'Մալաթիա-Սեբաստիա', 'Malatia-Sebastia', 'TRUE'],
    ['D004', 'Шенгавит', 'Շենգավիթ', 'Shengavit', 'TRUE'],
    ['D005', 'Норк-Мараш', 'Նորք-Մարաշ', 'Nork-Marash', 'TRUE'],
    ['D006', 'Давташен', 'Դավթաշեն', 'Davtashen', 'TRUE'],
    ['D007', 'Канакер-Зейтун', 'Կանաքեռ-Զեյթուն', 'Kanaker-Zeytun', 'TRUE'],
    ['D008', 'Эребуни', 'Էրեբունի', 'Erebuni', 'TRUE'],
    ['D009', 'Нубарашен', 'Նուբարաշեն', 'Nubarashen', 'TRUE'],
    ['D010', 'Арабкир', 'Արաբկիր', 'Arabkir', 'TRUE'],
    ['D011', 'Аван', 'Ավան', 'Avan', 'TRUE'],
    ['D012', 'Норк', 'Նորք', 'Nor Nork', 'TRUE'],
]

HEADERS = ['district_id', 'name_ru', 'name_am', 'name_en', 'is_active']


def main():
    """Заполнить таблицу Districts в Google Sheets"""
    
    print("=" * 60)
    print("🚀 ЗАПОЛНЕНИЕ ТАБЛИЦЫ DISTRICTS")
    print("=" * 60)
    print()
    
    # Проверяем переменные окружения
    credentials_path = os.getenv('GOOGLE_SHEETS_CREDENTIALS')
    spreadsheet_id = os.getenv('SPREADSHEET_ID')
    
    if not credentials_path:
        print("❌ Ошибка: GOOGLE_SHEETS_CREDENTIALS не установлен в .env")
        return 1
    
    if not spreadsheet_id:
        print("❌ Ошибка: SPREADSHEET_ID не установлен в .env")
        return 1
    
    if not os.path.exists(credentials_path):
        print(f"❌ Ошибка: Файл credentials не найден: {credentials_path}")
        return 1
    
    print(f"📁 Credentials: {credentials_path}")
    print(f"📊 Spreadsheet ID: {spreadsheet_id}")
    print()
    
    try:
        # Подключение к Google Sheets
        print("🔗 Подключение к Google Sheets...")
        scope = [
            'https://spreadsheets.google.com/feeds',
            'https://www.googleapis.com/auth/drive'
        ]
        
        creds = Credentials.from_service_account_file(
            credentials_path,
            scopes=scope
        )
        
        client = gspread.authorize(creds)
        spreadsheet = client.open_by_key(spreadsheet_id)
        print(f"✅ Подключено к: {spreadsheet.title}")
        print()
        
        # Получаем или создаем лист Districts
        print("📋 Поиск листа 'districts'...")
        try:
            worksheet = spreadsheet.worksheet('districts')
            print("✅ Лист 'districts' найден")
        except gspread.exceptions.WorksheetNotFound:
            print("⚠️  Лист 'districts' не найден, создаю...")
            worksheet = spreadsheet.add_worksheet(title='districts', rows=100, cols=5)
            print("✅ Лист 'districts' создан")
        
        print()
        
        # Проверяем заголовки
        print("🔍 Проверка заголовков...")
        try:
            existing_headers = worksheet.row_values(1)
            if existing_headers != HEADERS:
                print("⚠️  Заголовки не совпадают, обновляю...")
                worksheet.update('A1:E1', [HEADERS])
                print("✅ Заголовки обновлены")
            else:
                print("✅ Заголовки корректные")
        except:
            print("⚠️  Заголовки отсутствуют, добавляю...")
            worksheet.update('A1:E1', [HEADERS])
            print("✅ Заголовки добавлены")
        
        print()
        
        # Проверяем существующие данные
        print("🔍 Проверка существующих данных...")
        existing_data = worksheet.get_all_values()
        existing_count = len(existing_data) - 1  # Минус заголовок
        
        if existing_count > 0:
            print(f"⚠️  Таблица уже содержит {existing_count} записей:")
            for row in existing_data[1:]:  # Пропускаем заголовок
                print(f"  • {row[0]}: {row[1]}")
            print()
            
            response = input("❓ Очистить и перезаписать? (y/N): ")
            if response.lower() != 'y':
                print("❌ Отменено пользователем")
                return 0
            
            # Очищаем всё кроме заголовков
            print("🗑️  Очистка данных...")
            worksheet.delete_rows(2, len(existing_data))
            print("✅ Таблица очищена")
            print()
        else:
            print("✅ Таблица пустая, готова к заполнению")
            print()
        
        # Добавляем данные
        print(f"📝 Добавление {len(DISTRICTS)} районов...")
        worksheet.update('A2:E13', DISTRICTS)
        print("✅ Данные добавлены!")
        print()
        
        # Выводим список добавленных районов
        print("=" * 60)
        print("📋 ДОБАВЛЕННЫЕ РАЙОНЫ:")
        print("=" * 60)
        for i, district in enumerate(DISTRICTS, 1):
            print(f"{i:2d}. {district[0]} | {district[1]:20s} | {district[2]:20s} | {district[3]}")
        
        print()
        print("=" * 60)
        print("🎉 ГОТОВО!")
        print("=" * 60)
        print()
        print(f"✅ Добавлено районов: {len(DISTRICTS)}")
        print(f"📊 Таблица: {spreadsheet.title}")
        print(f"📄 Лист: districts")
        print(f"🔗 URL: {spreadsheet.url}")
        print()
        
        return 0
        
    except gspread.exceptions.APIError as e:
        print(f"\n❌ Ошибка Google Sheets API: {e}")
        print("💡 Убедитесь, что:")
        print("   1. Service Account имеет доступ к таблице")
        print("   2. В Google Cloud включен Sheets API")
        return 1
        
    except Exception as e:
        print(f"\n❌ Непредвиденная ошибка: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    import sys
    sys.exit(main())
