"""
database/google_sheets.py
CRUD операции с Google Sheets для MVP
Обновлено: добавлены методы для FSM и новых функций
"""

import gspread
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class GoogleSheetsDB:
    """Класс для работы с Google Sheets как базой данных"""
    
    def __init__(self, credentials_path: str, spreadsheet_id: str):
        """
        Инициализация подключения к Google Sheets
        
        Args:
            credentials_path: Путь к JSON файлу с credentials
            spreadsheet_id: ID Google Spreadsheet
        """
        try:
            self.gc = gspread.service_account(filename=credentials_path)
            self.spreadsheet = self.gc.open_by_key(spreadsheet_id)
            logger.info(f"Подключено к Google Sheets: {self.spreadsheet.title}")
            
            # Инициализация листов
            self._init_sheets()
            
        except Exception as e:
            logger.error(f"Ошибка подключения к Google Sheets: {e}")
            raise
    
    def _init_sheets(self):
        """Создание необходимых листов если они не существуют"""
        required_sheets = {
            'users': ['telegram_id', 'role', 'name', 'phone', 'language', 'district', 
                     'created_at', 'updated_at', 'is_active'],
            'requests': ['request_id', 'client_telegram_id', 'client_name', 'client_phone',
                        'product_name', 'product_type', 'product_brand', 'product_model',
                        'district', 'center_id', 'center_name', 'description',
                        'photo_file_id_1', 'photo_file_id_2', 'photo_file_id_3',
                        'status', 'rejection_reason', 'comment',
                        'created_at', 'updated_at', 'completed_at',
                        'can_delete_until', 'edit_count', 'is_deleted',
                        'service_center_telegram_id'],
            'service_centers': ['center_id', 'telegram_id', 'name', 'phone', 'district', 'address',
                               'working_hours', 'specializations', 'is_active', 'is_approved',
                               'monthly_limit', 'current_month_count',
                               'created_at', 'updated_at'],
            'price_lists': ['sc_telegram_id', 'service_name', 'price_min', 'price_max',
                           'currency', 'created_at', 'updated_at'],
            'districts': ['district_id', 'name_ru', 'name_am', 'name_en', 'is_active'],
            'messages': ['message_id', 'request_id', 'from_telegram_id', 'to_telegram_id',
                        'message_text', 'created_at']
        }
        
        existing_sheets = [ws.title for ws in self.spreadsheet.worksheets()]
        
        for sheet_name, headers in required_sheets.items():
            if sheet_name not in existing_sheets:
                logger.info(f"Создание листа: {sheet_name}")
                worksheet = self.spreadsheet.add_worksheet(title=sheet_name, rows=1000, cols=len(headers))
                worksheet.update([headers], 'A1')
            else:
                logger.info(f"Лист {sheet_name} уже существует")
    
    def _get_worksheet(self, name: str):
        """Получить лист по имени"""
        try:
            return self.spreadsheet.worksheet(name)
        except gspread.exceptions.WorksheetNotFound:
            logger.error(f"Лист {name} не найден")
            raise
    
    def _get_next_id(self, worksheet_name: str, id_column: str = 'A') -> int:
        """Получить следующий ID для новой записи"""
        ws = self._get_worksheet(worksheet_name)
        values = ws.col_values(1)[1:]  # Пропускаем заголовок
        
        if not values:
            return 1
        
        # Для requests используем формат REQ00001
        if worksheet_name == 'requests':
            ids = []
            for v in values:
                if v.startswith('REQ'):
                    try:
                        # Извлекаем число из REQ00001
                        num = int(v[3:])
                        ids.append(num)
                    except ValueError:
                        continue
            return max(ids) + 1 if ids else 1
        
        return len(values) + 1
    
    # ==================== USERS ====================
    
    def create_user(self, telegram_id: int, role: str, name: str, phone: str, 
                   language: str = 'am', district: str = '') -> bool:
        """Создать нового пользователя"""
        try:
            ws = self._get_worksheet('users')
            now = datetime.now().isoformat()
            
            row = [
                str(telegram_id), role, name, phone, language, district,
                now, now, 'TRUE'
            ]
            
            ws.append_row(row)
            logger.info(f"Создан пользователь: {telegram_id}, роль: {role}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка создания пользователя: {e}")
            return False
    
    def get_user(self, telegram_id: int) -> Optional[Dict]:
        """Получить данные пользователя"""
        try:
            ws = self._get_worksheet('users')
            records = ws.get_all_records()
            
            for record in records:
                if str(record['telegram_id']) == str(telegram_id):
                    return record
            
            return None
            
        except Exception as e:
            logger.error(f"Ошибка получения пользователя: {e}")
            return None
    
    def update_user(self, telegram_id: int, **kwargs) -> bool:
        """Обновить данные пользователя"""
        try:
            ws = self._get_worksheet('users')
            cell = ws.find(str(telegram_id))
            
            if not cell:
                logger.warning(f"Пользователь {telegram_id} не найден")
                return False
            
            row_number = cell.row
            headers = ws.row_values(1)
            
            # Обновляем указанные поля
            for key, value in kwargs.items():
                if key in headers:
                    col_number = headers.index(key) + 1
                    ws.update_cell(row_number, col_number, str(value))
            
            # Обновляем updated_at
            updated_at_col = headers.index('updated_at') + 1
            ws.update_cell(row_number, updated_at_col, datetime.now().isoformat())
            
            logger.info(f"Обновлен пользователь: {telegram_id}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка обновления пользователя: {e}")
            return False
    
    # ==================== REQUESTS ====================
    
    def create_request(self, request_data: dict) -> Optional[str]:
        """
        Создать новую заявку
        
        Args:
            request_data: Словарь с данными заявки
            
        Returns:
            str: ID созданной заявки или None
        """
        try:
            ws = self._get_worksheet('requests')
            next_id = self._get_next_id('requests')
            request_id = f"REQ{next_id:05d}"  # REQ00001, REQ00002, etc.
            now = datetime.now().isoformat()
            can_delete_until = (datetime.now() + timedelta(hours=2)).isoformat()
            
            # Подготавливаем строку для вставки
            row = [
                request_id,
                str(request_data.get('client_telegram_id', '')),
                request_data.get('client_name', ''),
                request_data.get('client_phone', ''),
                request_data.get('product_name', ''),
                request_data.get('product_type', ''),
                request_data.get('product_brand', ''),
                request_data.get('product_model', ''),
                request_data.get('district', ''),
                request_data.get('center_id', ''),
                request_data.get('center_name', ''),
                request_data.get('description', ''),
                request_data.get('photo_file_id_1', ''),
                request_data.get('photo_file_id_2', ''),
                request_data.get('photo_file_id_3', ''),
                request_data.get('status', 'NEW'),
                '',  # rejection_reason
                '',  # comment
                request_data.get('created_at', now),
                request_data.get('created_at', now),  # updated_at
                '',  # completed_at
                can_delete_until,
                0,   # edit_count
                'FALSE',  # is_deleted
                ''   # service_center_telegram_id
            ]
            
            ws.append_row(row)
            logger.info(f"Создана заявка: {request_id}")
            return request_id
            
        except Exception as e:
            logger.error(f"Ошибка создания заявки: {e}")
            return None
    
    def get_request(self, request_id: str) -> Optional[Dict]:
        """Получить заявку по ID"""
        try:
            ws = self._get_worksheet('requests')
            records = ws.get_all_records()
            
            for record in records:
                if record['request_id'] == request_id:
                    return record
            
            return None
            
        except Exception as e:
            logger.error(f"Ошибка получения заявки: {e}")
            return None
    
    def get_user_requests(self, telegram_id: int, role: str = 'CLIENT') -> List[Dict]:
        """Получить заявки пользователя"""
        try:
            ws = self._get_worksheet('requests')
            records = ws.get_all_records()
            
            if role == 'CLIENT':
                user_requests = [r for r in records if str(r['client_telegram_id']) == str(telegram_id)]
            else:  # SERVICE_CENTER
                user_requests = [r for r in records if str(r.get('service_center_telegram_id', '')) == str(telegram_id)]
            
            return user_requests
            
        except Exception as e:
            logger.error(f"Ошибка получения заявок пользователя: {e}")
            return []
    
    def get_requests_by_district(self, district: str, status: str = 'NEW') -> List[Dict]:
        """Получить заявки по району и статусу"""
        try:
            ws = self._get_worksheet('requests')
            records = ws.get_all_records()
            
            requests = [
                r for r in records 
                if r['district'] == district and r['status'] == status
            ]
            
            return requests
            
        except Exception as e:
            logger.error(f"Ошибка получения заявок по району: {e}")
            return []
    
    def update_request(self, request_id: str, **kwargs) -> bool:
        """Обновить заявку"""
        try:
            ws = self._get_worksheet('requests')
            cell = ws.find(request_id)
            
            if not cell:
                logger.warning(f"Заявка {request_id} не найдена")
                return False
            
            row_number = cell.row
            headers = ws.row_values(1)
            
            for key, value in kwargs.items():
                if key in headers:
                    col_number = headers.index(key) + 1
                    ws.update_cell(row_number, col_number, str(value) if value else '')
            
            # Обновляем updated_at
            if 'updated_at' in headers:
                updated_at_col = headers.index('updated_at') + 1
                ws.update_cell(row_number, updated_at_col, datetime.now().isoformat())
            
            logger.info(f"Обновлена заявка: {request_id}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка обновления заявки: {e}")
            return False
    
    # ==================== SERVICE CENTERS ====================
    
    def create_service_center(self, telegram_id: int, name: str, phone: str,
                             district: str, address: str = '', working_hours: str = '',
                             specializations: str = '', monthly_limit: int = 50) -> bool:
        """Создать сервисный центр"""
        try:
            ws = self._get_worksheet('service_centers')
            
            # Генерируем center_id
            records = ws.get_all_records()
            next_num = len(records) + 1
            center_id = f"SC{next_num:03d}"  # SC001, SC002, etc.
            
            now = datetime.now().isoformat()
            
            row = [
                center_id,
                str(telegram_id), 
                name, 
                phone, 
                district, 
                address,
                working_hours, 
                specializations, 
                'TRUE',  # is_active
                'FALSE',  # is_approved
                str(monthly_limit),
                '0',  # current_month_count
                now, 
                now
            ]
            
            ws.append_row(row)
            logger.info(f"Создан сервисный центр: {name} ({center_id})")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка создания СЦ: {e}")
            return False
    
    def get_service_center(self, center_id: str = None, telegram_id: int = None) -> Optional[Dict]:
        """
        Получить данные сервисного центра по center_id или telegram_id
        
        Args:
            center_id: ID сервисного центра (SC001, SC002, etc.)
            telegram_id: Telegram ID владельца СЦ
            
        Returns:
            dict: Данные СЦ или None
        """
        try:
            ws = self._get_worksheet('service_centers')
            records = ws.get_all_records()
            
            for record in records:
                if center_id and record.get('center_id') == center_id:
                    return record
                if telegram_id and str(record.get('telegram_id')) == str(telegram_id):
                    return record
            
            return None
            
        except Exception as e:
            logger.error(f"Ошибка получения СЦ: {e}")
            return None
    
    def get_service_centers_by_district(self, district: str, 
                                       approved_only: bool = False) -> List[Dict]:
        """Получить сервисные центры по району"""
        try:
            ws = self._get_worksheet('service_centers')
            records = ws.get_all_records()
            
            centers = [r for r in records if r['district'] == district and r.get('is_active') != 'FALSE']
            
            if approved_only:
                centers = [c for c in centers if c.get('is_approved') == 'TRUE']
            
            return centers
            
        except Exception as e:
            logger.error(f"Ошибка получения СЦ по району: {e}")
            return []
        
    
    def get_all_districts(self) -> List[Dict]:
        """Получить список всех активных районов"""
        try:
            ws = self._get_worksheet('districts')
            records = ws.get_all_records()
        
            # Фильтруем только активные районы
            active_districts = [r for r in records if r.get('is_active') != 'FALSE']
        
            logger.info(f"Получено {len(active_districts)} активных районов")
            return active_districts
        
        except Exception as e:
            logger.error(f"Ошибка получения списка районов: {e}")
            return []

    def increment_sc_request_count(self, center_id: str) -> bool:
        """
        Увеличить счетчик принятых заявок для СЦ
    
        Args:
            center_id: ID сервисного центра (SC001, SC002, etc.)
        
        Returns:
        bool: True если успешно
        """
        try:
            ws = self._get_worksheet('service_centers')
            cell = ws.find(center_id)
        
            if not cell:
                logger.warning(f"СЦ {center_id} не найден")
                return False
        
            row_number = cell.row
            headers = ws.row_values(1)
        
            # Получаем текущее значение счетчика
            count_col = headers.index('current_month_count') + 1
            current_count = int(ws.cell(row_number, count_col).value or 0)
            new_count = current_count + 1
        
            # Обновляем счетчик
            ws.update_cell(row_number, count_col, str(new_count))
        
            # Обновляем updated_at
            updated_at_col = headers.index('updated_at') + 1
            ws.update_cell(row_number, updated_at_col, datetime.now().isoformat())
        
            logger.info(f"Увеличен счетчик заявок для СЦ {center_id}: {new_count}")
            return True
        
        except Exception as e:
            logger.error(f"Ошибка увеличения счетчика СЦ: {e}")
            return False
    
    # ==================== PRICE LISTS ====================
    
    def add_price_list_item(self, sc_telegram_id: int, service_name: str,
                           price_min: float, price_max: float, currency: str = 'AMD') -> bool:
        """
        Добавить позицию в прайс-лист
        ОБНОВЛЕНО: Использует новую структуру с sc_telegram_id
        """
        try:
            ws = self._get_worksheet('price_lists')
            now = datetime.now().isoformat()
            
            # НОВАЯ структура строки
            row = [
                str(sc_telegram_id),   # sc_telegram_id
                service_name,          # service_name
                str(price_min),        # price_min
                str(price_max),        # price_max
                currency,              # currency
                now,                   # created_at
                now                    # updated_at
            ]
            
            ws.append_row(row)
            logger.info(f"Добавлена позиция в прайс-лист СЦ {sc_telegram_id}: {service_name}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка добавления в прайс-лист: {e}")
            return False
    
    
    def get_price_list(self, sc_telegram_id: int) -> List[Dict]:
        """
        Получить прайс-лист сервисного центра по telegram_id
        ОБНОВЛЕНО: Использует sc_telegram_id напрямую
        """
        try:
            ws = self._get_worksheet('price_lists')
            records = ws.get_all_records()
            
            # Фильтруем по sc_telegram_id
            return [r for r in records if str(r.get('sc_telegram_id')) == str(sc_telegram_id)]
            
        except Exception as e:
            logger.error(f"Ошибка получения прайс-листа: {e}")
            return []
    
    
    def get_price_for_device(self, sc_telegram_id: int, device_type: str) -> List[Dict]:
        """
        Получить цены для конкретного типа устройства в СЦ
        ОБНОВЛЕНО: Ищет по sc_telegram_id и проверяет service_name
        
        Args:
            sc_telegram_id: Telegram ID сервисного центра
            device_type: Тип устройства (Smartphone, Laptop, и т.д.)
            
        Returns:
            list: Список услуг для данного типа устройства
        """
        try:
            ws = self._get_worksheet('price_lists')
            records = ws.get_all_records()
            
            result = []
            for record in records:
                # Проверяем sc_telegram_id и что service_name начинается с device_type
                if (str(record.get('sc_telegram_id')) == str(sc_telegram_id) and 
                    record.get('service_name', '').startswith(device_type + ' -')):
                    result.append(record)
            
            return result
            
        except Exception as e:
            logger.error(f"Ошибка получения цен для устройства: {e}")
            return []
    
    
    # ==================== MESSAGES ====================
    
    def save_message(self, request_id: str, from_telegram_id: int,
                    to_telegram_id: int, message_text: str) -> bool:
        """Сохранить сообщение в чате"""
        try:
            ws = self._get_worksheet('messages')
            message_id = self._get_next_id('messages')
            now = datetime.now().isoformat()
            
            row = [
                str(message_id), request_id, str(from_telegram_id),
                str(to_telegram_id), message_text, now
            ]
            
            ws.append_row(row)
            return True
            
        except Exception as e:
            logger.error(f"Ошибка сохранения сообщения: {e}")
            return False
    
    def get_chat_messages(self, request_id: str, limit: int = 50) -> List[Dict]:
        """Получить историю чата по заявке"""
        try:
            ws = self._get_worksheet('messages')
            records = ws.get_all_records()
            
            messages = [r for r in records if r['request_id'] == request_id]
            
            # Сортируем по created_at и ограничиваем количество
            messages.sort(key=lambda x: x['created_at'], reverse=True)
            return messages[:limit]
            
        except Exception as e:
            logger.error(f"Ошибка получения сообщений: {e}")
            return []
    
    # ==================== АЛИАСЫ ДЛЯ СОВМЕСТИМОСТИ ====================
    
    def get_request_by_id(self, request_id: str) -> Optional[Dict]:
        """Алиас для get_request()"""
        return self.get_request(request_id)
    
    def add_chat_message(self, request_id: str, from_telegram_id: int,
                        to_telegram_id: int, message_text: str) -> bool:
        """Алиас для save_message()"""
        return self.save_message(request_id, from_telegram_id, to_telegram_id, message_text)
    
    def get_chat_history(self, request_id: str, limit: int = 50) -> List[Dict]:
        """Алиас для get_chat_messages()"""
        return self.get_chat_messages(request_id, limit)
    
    def get_user_by_telegram_id(self, telegram_id: int) -> Optional[Dict]:
        """Алиас для get_user()"""
        return self.get_user(telegram_id)
    
    def get_service_center_by_telegram_id(self, telegram_id: int) -> Optional[Dict]:
        """Алиас для get_service_center()"""
        return self.get_service_center(telegram_id=telegram_id)