"""
Драйвер для работы с PostgreSQL
"""

import psycopg2
import psycopg2.extras
from dotenv import load_dotenv
import os
import inspect
from typing import Type, Any, List, Dict, Optional

# Загружаем переменные окружения
load_dotenv()


class PostgresSQLDriver:
    """Класс для работы с PostgreSQL"""
    
    def __init__(self):
        self.connection = None
        self.cursor = None
        
        # Параметры подключения из .env
        self.db_config = {
            'host': os.getenv('DB_HOST', 'localhost'),
            'database': os.getenv('DB_NAME', 'booking'),
            'user': os.getenv('DB_USER', 'postgres'),
            'password': os.getenv('DB_PASSWORD', 'postgres'),
            'port': os.getenv('DB_PORT', '5432')
        }
    
    def __enter__(self):
        """Контекстный менеджер - вход"""
        try:
            self.connection = psycopg2.connect(**self.db_config)
            self.cursor = self.connection.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            return self
        except psycopg2.Error as e:
            print(f"Ошибка подключения к базе данных: {e}")
            raise ConnectionError(f"Не удалось подключиться к базе данных: {e}") from e
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Контекстный менеджер - выход"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            if exc_type:
                self.connection.rollback()
            else:
                self.connection.commit()
            self.connection.close()
    
    def _python_type_to_postgres(self, python_type: Type) -> str:
        """Преобразование Python типов в PostgreSQL типы"""
        type_mapping = {
            int: 'INTEGER',
            str: 'VARCHAR(255)',
            float: 'DECIMAL',
            bool: 'BOOLEAN',
            type(None): 'VARCHAR(255)',
        }
        
        # Обработка специальных типов
        if hasattr(python_type, '__name__'):
            if python_type.__name__ == 'date':
                return 'DATE'
            elif python_type.__name__ == 'time':
                return 'TIME'
            elif python_type.__name__ == 'datetime':
                return 'TIMESTAMP'
        
        return type_mapping.get(python_type, 'VARCHAR(255)')
    
    def _check_table_exists(self, table_name: str) -> bool:
        """Проверка существования таблицы"""
        query = """
        SELECT EXISTS (
            SELECT FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_name = %s
        );
        """
        self.cursor.execute(query, (table_name,))
        return self.cursor.fetchone()['exists']
    
    def create_table_from_model(self, model_class: Type) -> bool:
        """
        Создание таблицы на основе модели
        
        Args:
            model_class: Класс модели (например, User, Table, Booking)
            
        Returns:
            bool: True если таблица создана или уже существует
        """
        try:
            # Получаем имя таблицы из имени класса
            table_name = model_class.__name__.lower() + 's'  # users, tables, bookings
            
            # Проверяем, существует ли таблица
            if self._check_table_exists(table_name):
                print(f"Таблица '{table_name}' уже существует")
                return True
            
            # Получаем аннотации типов из класса
            annotations = getattr(model_class, '__annotations__', {})
            
            # Если аннотаций нет, используем __init__ метод
            if not annotations:
                sig = inspect.signature(model_class.__init__)
                annotations = {name: param.annotation for name, param in sig.parameters.items() 
                             if name != 'self' and param.annotation != inspect.Parameter.empty}
            
            # Строим SQL запрос
            columns = []
            
            # Добавляем id как SERIAL PRIMARY KEY
            columns.append("id SERIAL PRIMARY KEY")
            
            # Обрабатываем поля модели
            for field_name, field_type in annotations.items():
                if field_name == 'id':  # Пропускаем id, так как уже добавили
                    continue
                    
                postgres_type = self._python_type_to_postgres(field_type)
                
                # Специальная обработка для некоторых полей
                if field_name == 'email':
                    postgres_type = 'VARCHAR(255) UNIQUE'
                elif field_name in ['user_id', 'table_id']:
                    postgres_type = 'INTEGER'
                elif field_name == 'created_at':
                    postgres_type = 'TIMESTAMP DEFAULT CURRENT_TIMESTAMP'
                
                columns.append(f"{field_name} {postgres_type}")
            
            # Создаем SQL запрос
            create_table_sql = f"""
            CREATE TABLE IF NOT EXISTS {table_name} (
                {', '.join(columns)}
            );
            """
            
            print(f"Создаем таблицу '{table_name}'...")
            print(f"SQL: {create_table_sql}")
            
            self.cursor.execute(create_table_sql)
            print(f"Таблица '{table_name}' успешно создана")
            
            return True
            
        except psycopg2.Error as e:
            print(f"Ошибка при создании таблицы: {e}")
            return False
    
    def execute_query(self, query: str, params: Optional[tuple] = None) -> List[Dict]:
        """Выполнение SQL запроса с возвратом результата"""
        try:
            self.cursor.execute(query, params)
            return self.cursor.fetchall()
        except psycopg2.Error as e:
            print(f"Ошибка выполнения запроса: {e}")
            return []
    
    def execute_insert(self, query: str, params: Optional[tuple] = None) -> Optional[int]:
        """Выполнение INSERT запроса с возвратом ID"""
        try:
            self.cursor.execute(query, params)
            return self.cursor.fetchone()['id'] if self.cursor.description else None
        except psycopg2.Error as e:
            print(f"Ошибка выполнения INSERT: {e}")
            return None
    
    def execute_update_delete(self, query: str, params: Optional[tuple] = None) -> int:
        """Выполнение UPDATE/DELETE запроса с возвратом количества затронутых строк"""
        try:
            self.cursor.execute(query, params)
            return self.cursor.rowcount
        except psycopg2.Error as e:
            print(f"Ошибка выполнения UPDATE/DELETE: {e}")
            return 0

