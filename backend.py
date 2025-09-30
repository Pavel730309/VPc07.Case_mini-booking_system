"""
Backend логика для системы бронирования
"""

from typing import List, Dict, Optional
from datetime import date, time

from postgres_driver import PostgresSQLDriver
from models.user import User
from models.table import Table
from models.booking import Booking
from constants import (
    VALID_USER_ROLES, VALID_USER_STATUSES, VALID_TABLE_LOCATIONS,
    VALID_TABLE_STATUSES, VALID_BOOKING_STATUSES, ERROR_MESSAGES
)


def create_tables():
    """Создание всех таблиц в базе данных"""
    print("Создание таблиц в базе данных...")
    
    with PostgresSQLDriver() as db:
        # Создаем таблицы для всех моделей
        db.create_table_from_model(User)
        db.create_table_from_model(Table)
        db.create_table_from_model(Booking)
    
    print("Все таблицы созданы успешно!")


# ==================== CRUD операции для User ====================

def create_user(email: str, first_name: str, last_name: str, 
                role: str = "customer", status: str = "active") -> int:
    """Создание нового пользователя"""
    if not email or not first_name or not last_name:
        raise ValueError(ERROR_MESSAGES["empty_fields"])
    
    if role not in VALID_USER_ROLES:
        raise ValueError(ERROR_MESSAGES["invalid_role"].format(
            role=role, valid_roles=', '.join(VALID_USER_ROLES)
        ))
    
    if status not in VALID_USER_STATUSES:
        raise ValueError(ERROR_MESSAGES["invalid_status"].format(
            status=status, valid_statuses=', '.join(VALID_USER_STATUSES)
        ))
    
    with PostgresSQLDriver() as db:
        query = """
        INSERT INTO users (email, first_name, last_name, role, status)
        VALUES (%s, %s, %s, %s, %s)
        RETURNING id;
        """
        user_id = db.execute_insert(query, (email, first_name, last_name, role, status))
        if user_id is None:
            raise RuntimeError(ERROR_MESSAGES["user_creation_failed"])
        print(f"Пользователь создан с ID: {user_id}")
        return user_id


def get_all_users() -> List[Dict]:
    """Получение всех пользователей"""
    with PostgresSQLDriver() as db:
        query = "SELECT * FROM users ORDER BY id;"
        return db.execute_query(query)


def get_user_by_id(user_id: int) -> Optional[Dict]:
    """Получение пользователя по ID"""
    with PostgresSQLDriver() as db:
        query = "SELECT * FROM users WHERE id = %s;"
        result = db.execute_query(query, (user_id,))
        return result[0] if result else None


def update_user(user_id: int, email: str = None, first_name: str = None, 
                last_name: str = None, role: str = None, status: str = None) -> bool:
    """Обновление пользователя"""
    # Строим динамический запрос
    updates = []
    params = []
    
    if email is not None:
        updates.append("email = %s")
        params.append(email)
    if first_name is not None:
        updates.append("first_name = %s")
        params.append(first_name)
    if last_name is not None:
        updates.append("last_name = %s")
        params.append(last_name)
    if role is not None:
        updates.append("role = %s")
        params.append(role)
    if status is not None:
        updates.append("status = %s")
        params.append(status)
    
    if not updates:
        return False
    
    params.append(user_id)
    query = f"UPDATE users SET {', '.join(updates)} WHERE id = %s;"
    
    with PostgresSQLDriver() as db:
        rows_affected = db.execute_update_delete(query, tuple(params))
        return rows_affected > 0


def delete_user(user_id: int) -> bool:
    """Удаление пользователя"""
    with PostgresSQLDriver() as db:
        query = "DELETE FROM users WHERE id = %s;"
        rows_affected = db.execute_update_delete(query, (user_id,))
        return rows_affected > 0


# ==================== CRUD операции для Table ====================

def create_table(number: str, capacity: int, location: str, status: str = "available") -> int:
    """Создание нового стола"""
    if not number or capacity <= 0:
        raise ValueError("Номер стола не может быть пустым, а вместимость должна быть больше 0")
    
    if location not in VALID_TABLE_LOCATIONS:
        raise ValueError(f"Недопустимое расположение: {location}. Допустимые: {', '.join(VALID_TABLE_LOCATIONS)}")
    
    if status not in VALID_TABLE_STATUSES:
        raise ValueError(f"Недопустимый статус: {status}. Допустимые: {', '.join(VALID_TABLE_STATUSES)}")
    
    with PostgresSQLDriver() as db:
        query = """
        INSERT INTO tables (number, capacity, location, status)
        VALUES (%s, %s, %s, %s)
        RETURNING id;
        """
        table_id = db.execute_insert(query, (number, capacity, location, status))
        if table_id is None:
            raise RuntimeError("Не удалось создать стол")
        print(f"Стол создан с ID: {table_id}")
        return table_id


def get_all_tables() -> List[Dict]:
    """Получение всех столов"""
    with PostgresSQLDriver() as db:
        query = "SELECT * FROM tables ORDER BY id;"
        return db.execute_query(query)


def get_table_by_id(table_id: int) -> Optional[Dict]:
    """Получение стола по ID"""
    with PostgresSQLDriver() as db:
        query = "SELECT * FROM tables WHERE id = %s;"
        result = db.execute_query(query, (table_id,))
        return result[0] if result else None


def update_table(table_id: int, number: str = None, capacity: int = None, 
                 location: str = None, status: str = None) -> bool:
    """Обновление стола"""
    updates = []
    params = []
    
    if number is not None:
        updates.append("number = %s")
        params.append(number)
    if capacity is not None:
        updates.append("capacity = %s")
        params.append(capacity)
    if location is not None:
        updates.append("location = %s")
        params.append(location)
    if status is not None:
        updates.append("status = %s")
        params.append(status)
    
    if not updates:
        return False
    
    params.append(table_id)
    query = f"UPDATE tables SET {', '.join(updates)} WHERE id = %s;"
    
    with PostgresSQLDriver() as db:
        rows_affected = db.execute_update_delete(query, tuple(params))
        return rows_affected > 0


def delete_table(table_id: int) -> bool:
    """Удаление стола"""
    with PostgresSQLDriver() as db:
        query = "DELETE FROM tables WHERE id = %s;"
        rows_affected = db.execute_update_delete(query, (table_id,))
        return rows_affected > 0


# ==================== CRUD операции для Booking ====================

def create_booking(user_id: int, table_id: int, booking_date: date, 
                   time_start: time, time_end: time, guest_count: int, 
                   status: str = "confirmed") -> int:
    """Создание нового бронирования"""
    if user_id <= 0 or table_id <= 0 or guest_count <= 0:
        raise ValueError("ID пользователя, ID стола и количество гостей должны быть больше 0")
    
    if time_start >= time_end:
        raise ValueError("Время начала должно быть раньше времени окончания")
    
    if status not in VALID_BOOKING_STATUSES:
        raise ValueError(f"Недопустимый статус: {status}. Допустимые: {', '.join(VALID_BOOKING_STATUSES)}")
    
    # Проверяем доступность стола
    if not check_table_availability(table_id, booking_date, time_start, time_end):
        raise ValueError("Стол недоступен в указанное время")
    
    with PostgresSQLDriver() as db:
        query = """
        INSERT INTO bookings (user_id, table_id, date, time_start, time_end, guest_count, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING id;
        """
        booking_id = db.execute_insert(query, (user_id, table_id, booking_date, 
                                               time_start, time_end, guest_count, status))
        if booking_id is None:
            raise RuntimeError("Не удалось создать бронирование")
        print(f"Бронирование создано с ID: {booking_id}")
        return booking_id


def get_all_bookings() -> List[Dict]:
    """Получение всех бронирований"""
    with PostgresSQLDriver() as db:
        query = """
        SELECT b.*, u.first_name, u.last_name, u.email, t.number as table_number
        FROM bookings b
        JOIN users u ON b.user_id = u.id
        JOIN tables t ON b.table_id = t.id
        ORDER BY b.date, b.time_start;
        """
        return db.execute_query(query)


def get_booking_by_id(booking_id: int) -> Optional[Dict]:
    """Получение бронирования по ID"""
    with PostgresSQLDriver() as db:
        query = """
        SELECT b.*, u.first_name, u.last_name, u.email, t.number as table_number
        FROM bookings b
        JOIN users u ON b.user_id = u.id
        JOIN tables t ON b.table_id = t.id
        WHERE b.id = %s;
        """
        result = db.execute_query(query, (booking_id,))
        return result[0] if result else None


def update_booking(booking_id: int, user_id: int = None, table_id: int = None,
                   booking_date: date = None, time_start: time = None, 
                   time_end: time = None, guest_count: int = None, 
                   status: str = None) -> bool:
    """Обновление бронирования"""
    updates = []
    params = []
    
    if user_id is not None:
        updates.append("user_id = %s")
        params.append(user_id)
    if table_id is not None:
        updates.append("table_id = %s")
        params.append(table_id)
    if booking_date is not None:
        updates.append("date = %s")
        params.append(booking_date)
    if time_start is not None:
        updates.append("time_start = %s")
        params.append(time_start)
    if time_end is not None:
        updates.append("time_end = %s")
        params.append(time_end)
    if guest_count is not None:
        updates.append("guest_count = %s")
        params.append(guest_count)
    if status is not None:
        updates.append("status = %s")
        params.append(status)
    
    if not updates:
        return False
    
    params.append(booking_id)
    query = f"UPDATE bookings SET {', '.join(updates)} WHERE id = %s;"
    
    with PostgresSQLDriver() as db:
        rows_affected = db.execute_update_delete(query, tuple(params))
        return rows_affected > 0


def delete_booking(booking_id: int) -> bool:
    """Удаление бронирования"""
    with PostgresSQLDriver() as db:
        query = "DELETE FROM bookings WHERE id = %s;"
        rows_affected = db.execute_update_delete(query, (booking_id,))
        return rows_affected > 0


# ==================== Бизнес-логика ====================

def check_table_availability(table_id: int, booking_date: date, 
                           time_start: time, time_end: time, 
                           exclude_booking_id: Optional[int] = None) -> bool:
    """
    Проверка доступности стола на определенное время
    
    Args:
        table_id: ID стола
        booking_date: Дата бронирования
        time_start: Время начала
        time_end: Время окончания
        exclude_booking_id: ID бронирования для исключения (при обновлении)
    
    Returns:
        bool: True если стол доступен, False если занят
    """
    with PostgresSQLDriver() as db:
        # Проверяем, существует ли стол
        table = get_table_by_id(table_id)
        if not table:
            print(f"Стол с ID {table_id} не найден")
            return False
        
        # Проверяем статус стола
        if table['status'] != 'available':
            print(f"Стол {table['number']} недоступен (статус: {table['status']})")
            return False
        
        # Строим запрос для проверки пересечений
        query = """
        SELECT COUNT(*) as conflict_count
        FROM bookings
        WHERE table_id = %s 
        AND date = %s
        AND status != 'cancelled'
        AND (
            (time_start < %s AND time_end > %s) OR  -- Новое бронирование начинается во время существующего
            (time_start < %s AND time_end > %s) OR  -- Новое бронирование заканчивается во время существующего
            (time_start >= %s AND time_end <= %s)   -- Новое бронирование полностью внутри существующего
        )
        """
        
        params = [table_id, booking_date, time_end, time_start, time_end, time_start, time_start, time_end]
        
        # Исключаем определенное бронирование (при обновлении)
        if exclude_booking_id:
            query += " AND id != %s"
            params.append(exclude_booking_id)
        
        result = db.execute_query(query, tuple(params))
        conflict_count = result[0]['conflict_count'] if result else 0
        
        is_available = conflict_count == 0
        
        if is_available:
            print(f"Стол {table['number']} доступен на {booking_date} с {time_start} до {time_end}")
        else:
            print(f"Стол {table['number']} занят на {booking_date} с {time_start} до {time_end}")
        
        return is_available


def get_available_tables(booking_date: date, time_start: time, time_end: time) -> List[Dict]:
    """Получение списка доступных столов на определенное время"""
    with PostgresSQLDriver() as db:
        query = """
        SELECT t.*
        FROM tables t
        WHERE t.status = 'available'
        AND t.id NOT IN (
            SELECT DISTINCT table_id
            FROM bookings
            WHERE date = %s
            AND status != 'cancelled'
            AND (
                (time_start < %s AND time_end > %s) OR
                (time_start < %s AND time_end > %s) OR
                (time_start >= %s AND time_end <= %s)
            )
        )
        ORDER BY t.capacity, t.number;
        """
        
        params = [booking_date, time_end, time_start, time_end, time_start, time_start, time_end]
        return db.execute_query(query, tuple(params))


# ==================== Тестовые данные ====================

def create_test_data():
    """Создание тестовых данных"""
    print("Создание тестовых данных...")
    
    # Создаем пользователей
    user1_id = create_user("ivan@example.com", "Иван", "Иванов", "customer")
    user2_id = create_user("maria@example.com", "Мария", "Петрова", "customer")
    user3_id = create_user("admin@restaurant.com", "Админ", "Админов", "admin")
    
    # Создаем столы
    table1_id = create_table("A1", 2, "hall", "available")
    table2_id = create_table("A2", 4, "hall", "available")
    table3_id = create_table("B1", 6, "terrace", "available")
    table4_id = create_table("V1", 4, "vip_room", "available")
    
    # Создаем бронирования
    from datetime import date, time
    
    # Бронирование на сегодня
    today = date.today()
    booking1_id = create_booking(user1_id, table1_id, today, 
                                time(19, 0), time(21, 0), 2, "confirmed")
    
    # Бронирование на завтра
    tomorrow = date(today.year, today.month, today.day + 1)
    booking2_id = create_booking(user2_id, table2_id, tomorrow,
                                time(20, 0), time(22, 0), 4, "confirmed")
    
    print("Тестовые данные созданы успешно!")
    print(f"Создано пользователей: 3")
    print(f"Создано столов: 4")
    print(f"Создано бронирований: 2")


if __name__ == "__main__":
    # Создаем таблицы и тестовые данные при запуске
    create_tables()
    create_test_data()
    
    # Выводим информацию о созданных данных
    print("\n=== Пользователи ===")
    users = get_all_users()
    for user in users:
        print(f"ID: {user['id']}, Email: {user['email']}, Имя: {user['first_name']} {user['last_name']}")
    
    print("\n=== Столы ===")
    tables = get_all_tables()
    for table in tables:
        print(f"ID: {table['id']}, Номер: {table['number']}, Вместимость: {table['capacity']}, Расположение: {table['location']}")
    
    print("\n=== Бронирования ===")
    bookings = get_all_bookings()
    for booking in bookings:
        print(f"ID: {booking['id']}, Пользователь: {booking['first_name']} {booking['last_name']}, "
              f"Стол: {booking['table_number']}, Дата: {booking['date']}, "
              f"Время: {booking['time_start']}-{booking['time_end']}")
    
    # Тестируем проверку доступности
    print("\n=== Тест проверки доступности ===")
    from datetime import date, time
    
    # Проверяем доступность стола A1 на сегодня вечером
    is_available = check_table_availability(1, today, time(18, 0), time(20, 0))
    print(f"Стол A1 доступен на сегодня 18:00-20:00: {is_available}")
    
    # Проверяем доступность стола A1 на сегодня вечером (конфликт)
    is_available = check_table_availability(1, today, time(19, 30), time(21, 30))
    print(f"Стол A1 доступен на сегодня 19:30-21:30: {is_available}")

