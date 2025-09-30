"""
Константы для системы бронирования
"""

# Валидация ролей пользователей
VALID_USER_ROLES = {"customer", "admin", "manager"}

# Валидация статусов пользователей
VALID_USER_STATUSES = {"active", "inactive", "blocked"}

# Валидация расположений столов
VALID_TABLE_LOCATIONS = {"hall", "terrace", "vip_room"}

# Валидация статусов столов
VALID_TABLE_STATUSES = {"available", "occupied", "maintenance"}

# Валидация статусов бронирований
VALID_BOOKING_STATUSES = {"confirmed", "cancelled", "completed"}

# Сообщения об ошибках
ERROR_MESSAGES = {
    "empty_fields": "Email, имя и фамилия не могут быть пустыми",
    "invalid_role": "Недопустимая роль: {role}. Допустимые роли: {valid_roles}",
    "invalid_status": "Недопустимый статус: {status}. Допустимые статусы: {valid_statuses}",
    "invalid_table_number": "Номер стола не может быть пустым, а вместимость должна быть больше 0",
    "invalid_location": "Недопустимое расположение: {location}. Допустимые: {valid_locations}",
    "invalid_table_status": "Недопустимый статус: {status}. Допустимые: {valid_statuses}",
    "invalid_ids": "ID пользователя, ID стола и количество гостей должны быть больше 0",
    "invalid_time": "Время начала должно быть раньше времени окончания",
    "invalid_booking_status": "Недопустимый статус: {status}. Допустимые: {valid_statuses}",
    "table_unavailable": "Стол недоступен в указанное время",
    "user_creation_failed": "Не удалось создать пользователя",
    "table_creation_failed": "Не удалось создать стол",
    "booking_creation_failed": "Не удалось создать бронирование",
    "connection_failed": "Не удалось подключиться к базе данных: {error}"
}

