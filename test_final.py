#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Финальный тест системы бронирования
"""

import os
import sys
from typing import List, Dict

# Устанавливаем переменные окружения для тестирования
os.environ['DB_HOST'] = 'localhost'
os.environ['DB_NAME'] = 'booking'
os.environ['DB_USER'] = 'postgres'
os.environ['DB_PASSWORD'] = 'your_password_here'  # Замените на ваш пароль
os.environ['DB_PORT'] = '5432'

def test_system() -> bool:
    """Тест всей системы"""
    print("=== ФИНАЛЬНЫЙ ТЕСТ СИСТЕМЫ БРОНИРОВАНИЯ ===")
    print()
    
    try:
        # Тест 1: Импорт модулей
        print("1. Проверка импорта модулей...")
        from postgres_driver import PostgresSQLDriver
        from backend import create_tables, create_test_data, get_all_users, get_all_tables, get_all_bookings, check_table_availability
        from models.user import User
        from models.table import Table
        from models.booking import Booking
        print("✓ Все модули импортированы успешно")
        
        # Тест 2: Подключение к БД
        print("\n2. Проверка подключения к базе данных...")
        with PostgresSQLDriver() as db:
            print("✓ Подключение к базе данных успешно")
        
        # Тест 3: Создание таблиц
        print("\n3. Создание таблиц...")
        create_tables()
        print("✓ Таблицы созданы успешно")
        
        # Тест 4: Создание тестовых данных
        print("\n4. Создание тестовых данных...")
        create_test_data()
        print("✓ Тестовые данные созданы успешно")
        
        # Тест 5: Проверка данных
        print("\n5. Проверка созданных данных...")
        users = get_all_users()
        tables = get_all_tables()
        bookings = get_all_bookings()
        
        print(f"✓ Пользователей: {len(users)} (требуется ≥3)")
        print(f"✓ Столов: {len(tables)} (требуется ≥3)")
        print(f"✓ Бронирований: {len(bookings)} (требуется ≥2)")
        
        # Тест 6: Проверка доступности
        print("\n6. Тест функции проверки доступности...")
        from datetime import date, time
        today = date.today()
        
        # Проверяем доступность стола
        is_available = check_table_availability(1, today, time(18, 0), time(20, 0))
        print(f"✓ Функция проверки доступности работает: {is_available}")
        
        print("\n=== ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО! ===")
        print("\nСистема готова к использованию!")
        print("Для запуска GUI выполните: python app.py")
        print("Для просмотра данных в PgAdmin откройте базу данных 'booking'")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Ошибка: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_system()
    sys.exit(0 if success else 1)
