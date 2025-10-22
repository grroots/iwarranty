from telegram.ext import ConversationHandler


class States:
    """Общие состояния для всех пользователей"""
    
    # Выбор языка
    CHOOSING_LANGUAGE = 1
    
    # Регистрация
    REGISTRATION_TYPE = 10
    REGISTRATION_NAME = 11
    REGISTRATION_PHONE = 12
    REGISTRATION_COMPLETE = 13


class ClientStates:
    """Состояния для клиентов"""
    
    # Создание заявки
    REQUEST_DEVICE_TYPE = 100
    REQUEST_DEVICE_BRAND = 101
    REQUEST_DEVICE_MODEL = 102
    REQUEST_PROBLEM_DESCRIPTION = 103
    REQUEST_PHOTOS = 104
    REQUEST_DISTRICT = 105
    REQUEST_SELECT_SERVICE_CENTER = 106
    REQUEST_CONFIRM = 107
    REQUEST_CREATED = 108
    
    # Просмотр заявок
    VIEW_REQUESTS = 120
    VIEW_REQUEST_DETAILS = 121
    
    # Чат с сервисным центром
    CHAT_WITH_SERVICE = 130
    CHAT_MESSAGE = 131
    
    # Поиск сервисного центра
    SEARCH_DISTRICT = 140
    SEARCH_RESULTS = 141


class ServiceCenterStates:
    """Состояния для сервисных центров"""
    
    # Управление заявками
    VIEW_NEW_REQUESTS = 200
    VIEW_REQUEST_DETAILS = 201
    ACCEPT_REJECT_REQUEST = 202
    
    # Обновление статуса заявки
    UPDATE_STATUS = 210
    UPDATE_STATUS_CONFIRM = 211
    UPDATE_STATUS_COMMENT = 212
    
    # Чат с клиентом
    CHAT_WITH_CLIENT = 220
    CHAT_MESSAGE = 221
    
    # Управление прайс-листом
    PRICE_LIST_MENU = 230
    PRICE_LIST_ADD_SERVICE = 231
    PRICE_LIST_ADD_PRICE = 232
    PRICE_LIST_EDIT = 233
    PRICE_LIST_DELETE = 234
    
    # Статистика
    VIEW_STATISTICS = 240


class AdminStates:
    """Состояния для администраторов"""
    
    # Управление пользователями
    MANAGE_USERS = 300
    USER_DETAILS = 301
    
    # Управление сервисными центрами
    MANAGE_SERVICE_CENTERS = 310
    SERVICE_CENTER_APPROVE = 311
    SERVICE_CENTER_BLOCK = 312
    
    # Статистика
    VIEW_ADMIN_STATS = 320
    
    # Рассылка
    BROADCAST_MESSAGE = 330
    BROADCAST_CONFIRM = 331


# Хэлперы для работы с состояниями
def is_client_state(state):
    """Проверка, является ли состояние состоянием клиента"""
    return 100 <= state < 200


def is_service_center_state(state):
    """Проверка, является ли состояние состоянием СЦ"""
    return 200 <= state < 300


def is_admin_state(state):
    """Проверка, является ли состояние состоянием админа"""
    return 300 <= state < 400


def get_state_name(state):
    """Получить имя состояния для логирования"""
    
    # Общие состояния
    state_names = {
        States.CHOOSING_LANGUAGE: "CHOOSING_LANGUAGE",
        States.REGISTRATION_TYPE: "REGISTRATION_TYPE",
        States.REGISTRATION_NAME: "REGISTRATION_NAME",
        States.REGISTRATION_PHONE: "REGISTRATION_PHONE",
        States.REGISTRATION_COMPLETE: "REGISTRATION_COMPLETE",
    }
    
    # Состояния клиента
    client_state_names = {
        ClientStates.REQUEST_DEVICE_TYPE: "REQUEST_DEVICE_TYPE",
        ClientStates.REQUEST_DEVICE_BRAND: "REQUEST_DEVICE_BRAND",
        ClientStates.REQUEST_DEVICE_MODEL: "REQUEST_DEVICE_MODEL",
        ClientStates.REQUEST_PROBLEM_DESCRIPTION: "REQUEST_PROBLEM_DESCRIPTION",
        ClientStates.REQUEST_PHOTOS: "REQUEST_PHOTOS",
        ClientStates.REQUEST_DISTRICT: "REQUEST_DISTRICT",
        ClientStates.REQUEST_SELECT_SERVICE_CENTER: "REQUEST_SELECT_SERVICE_CENTER",
        ClientStates.REQUEST_CONFIRM: "REQUEST_CONFIRM",
        ClientStates.REQUEST_CREATED: "REQUEST_CREATED",
        ClientStates.VIEW_REQUESTS: "VIEW_REQUESTS",
        ClientStates.VIEW_REQUEST_DETAILS: "VIEW_REQUEST_DETAILS",
        ClientStates.CHAT_WITH_SERVICE: "CHAT_WITH_SERVICE",
        ClientStates.CHAT_MESSAGE: "CHAT_MESSAGE",
        ClientStates.SEARCH_DISTRICT: "SEARCH_DISTRICT",
        ClientStates.SEARCH_RESULTS: "SEARCH_RESULTS",
    }
    
    # Состояния СЦ
    sc_state_names = {
        ServiceCenterStates.VIEW_NEW_REQUESTS: "VIEW_NEW_REQUESTS",
        ServiceCenterStates.VIEW_REQUEST_DETAILS: "VIEW_REQUEST_DETAILS",
        ServiceCenterStates.ACCEPT_REJECT_REQUEST: "ACCEPT_REJECT_REQUEST",
        ServiceCenterStates.UPDATE_STATUS: "UPDATE_STATUS",
        ServiceCenterStates.UPDATE_STATUS_CONFIRM: "UPDATE_STATUS_CONFIRM",
        ServiceCenterStates.UPDATE_STATUS_COMMENT: "UPDATE_STATUS_COMMENT",
        ServiceCenterStates.CHAT_WITH_CLIENT: "CHAT_WITH_CLIENT",
        ServiceCenterStates.CHAT_MESSAGE: "CHAT_MESSAGE",
        ServiceCenterStates.PRICE_LIST_MENU: "PRICE_LIST_MENU",
        ServiceCenterStates.PRICE_LIST_ADD_SERVICE: "PRICE_LIST_ADD_SERVICE",
        ServiceCenterStates.PRICE_LIST_ADD_PRICE: "PRICE_LIST_ADD_PRICE",
        ServiceCenterStates.PRICE_LIST_EDIT: "PRICE_LIST_EDIT",
        ServiceCenterStates.PRICE_LIST_DELETE: "PRICE_LIST_DELETE",
        ServiceCenterStates.VIEW_STATISTICS: "VIEW_STATISTICS",
    }
    
    # Состояния админа
    admin_state_names = {
        AdminStates.MANAGE_USERS: "MANAGE_USERS",
        AdminStates.USER_DETAILS: "USER_DETAILS",
        AdminStates.MANAGE_SERVICE_CENTERS: "MANAGE_SERVICE_CENTERS",
        AdminStates.SERVICE_CENTER_APPROVE: "SERVICE_CENTER_APPROVE",
        AdminStates.SERVICE_CENTER_BLOCK: "SERVICE_CENTER_BLOCK",
        AdminStates.VIEW_ADMIN_STATS: "VIEW_ADMIN_STATS",
        AdminStates.BROADCAST_MESSAGE: "BROADCAST_MESSAGE",
        AdminStates.BROADCAST_CONFIRM: "BROADCAST_CONFIRM",
    }
    
    # Объединение всех словарей
    all_states = {**state_names, **client_state_names, **sc_state_names, **admin_state_names}
    
    return all_states.get(state, f"UNKNOWN_STATE_{state}")


# Константы для ConversationHandler
END = ConversationHandler.END