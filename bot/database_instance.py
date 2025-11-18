# bot/database_instance.py
"""
Модуль для хранения глобального экземпляра базы данных.
Используется для избежания циклических импортов.
"""

# Глобальная переменная для БД
db = None


def set_db(database_instance):
    """
    Устанавливает глобальный экземпляр базы данных
    
    Args:
        database_instance: Инициализированный объект GoogleSheetsDB
    """
    global db
    db = database_instance


def get_db():
    """
    Возвращает глобальный экземпляр базы данных
    
    Returns:
        GoogleSheetsDB: Экземпляр базы данных или None если не инициализирован
    """
    return db
