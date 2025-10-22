"""
database/google_sheets.py
CRUD операции с Google Sheets для MVP
"""

import gspread
from datetime import datetime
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
            'requests': ['request_id', 'client_telegram_id', 'sc_telegram_id', 
                        'device_type', 'device_brand', 'device_model', 'problem_description',
                        'photo_urls', 'status', 'district', 'created_at', 'updated_at'],
            'service_centers': ['telegram_id', 'name', 'phone', 'district', 'address',
                               'working_hours', 'specializations', 'is_approved', 
                               'created_at', 'updated_at'],
            'price_lists': ['sc_telegram_id', 'service_name', 'price_min', 'price_max',
                           'currency', 'created_at', 'updated_at'],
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
        
        # Для requests используем формат REQ-0001
        if worksheet_name == 'requests':
            ids = [int(v.split('-')[1]) for v in values if v.startswith('REQ-')]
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
    
    def create_request(self, client_telegram_id: int, device_type: str, 
                      device_brand: str, device_model: str, problem_description: str,
                      photo_urls: List[str], district: str) -> Optional[str]:
        """Создать новую заявку"""
        try:
            ws = self._get_worksheet('requests')
            request_id = f"REQ-{self._get_next_id('requests'):04d}"
            now = datetime.now().isoformat()
            
            row = [
                request_id, str(client_telegram_id), '', device_type, device_brand,
                device_model, problem_description, '|'.join(photo_urls), 'NEW',
                district, now, now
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
                    # Конвертируем photo_urls обратно в список
                    if record.get('photo_urls'):
                        record['photo_urls'] = record['photo_urls'].split('|')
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
                user_requests = [r for r in records if str(r['sc_telegram_id']) == str(telegram_id)]
            
            # Конвертируем photo_urls в список
            for request in user_requests:
                if request.get('photo_urls'):
                    request['photo_urls'] = request['photo_urls'].split('|')
            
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
            
            for request in requests:
                if request.get('photo_urls'):
                    request['photo_urls'] = request['photo_urls'].split('|')
            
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
                    if isinstance(value, list):
                        value = '|'.join(value)
                    ws.update_cell(row_number, col_number, str(value))
            
            # Обновляем updated_at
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
                             specializations: str = '') -> bool:
        """Создать сервисный центр"""
        try:
            ws = self._get_worksheet('service_centers')
            now = datetime.now().isoformat()
            
            row = [
                str(telegram_id), name, phone, district, address,
                working_hours, specializations, 'FALSE', now, now
            ]
            
            ws.append_row(row)
            logger.info(f"Создан сервисный центр: {name}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка создания СЦ: {e}")
            return False
    
    def get_service_center(self, telegram_id: int) -> Optional[Dict]:
        """Получить данные сервисного центра"""
        try:
            ws = self._get_worksheet('service_centers')
            records = ws.get_all_records()
            
            for record in records:
                if str(record['telegram_id']) == str(telegram_id):
                    return record
            
            return None
            
        except Exception as e:
            logger.error(f"Ошибка получения СЦ: {e}")
            return None
    
    def get_service_centers_by_district(self, district: str, 
                                       approved_only: bool = True) -> List[Dict]:
        """Получить сервисные центры по району"""
        try:
            ws = self._get_worksheet('service_centers')
            records = ws.get_all_records()
            
            centers = [r for r in records if r['district'] == district]
            
            if approved_only:
                centers = [c for c in centers if c['is_approved'] == 'TRUE']
            
            return centers
            
        except Exception as e:
            logger.error(f"Ошибка получения СЦ по району: {e}")
            return []
    
    # ==================== PRICE LISTS ====================
    
    def add_price_list_item(self, sc_telegram_id: int, service_name: str,
                           price_min: float, price_max: float, currency: str = 'AMD') -> bool:
        """Добавить позицию в прайс-лист"""
        try:
            ws = self._get_worksheet('price_lists')
            now = datetime.now().isoformat()
            
            row = [
                str(sc_telegram_id), service_name, str(price_min), str(price_max),
                currency, now, now
            ]
            
            ws.append_row(row)
            logger.info(f"Добавлена позиция в прайс-лист СЦ {sc_telegram_id}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка добавления в прайс-лист: {e}")
            return False
    
    def get_price_list(self, sc_telegram_id: int) -> List[Dict]:
        """Получить прайс-лист сервисного центра"""
        try:
            ws = self._get_worksheet('price_lists')
            records = ws.get_all_records()
            
            return [r for r in records if str(r['sc_telegram_id']) == str(sc_telegram_id)]
            
        except Exception as e:
            logger.error(f"Ошибка получения прайс-листа: {e}")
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