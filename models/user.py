"""
Модель пользователя для системы бронирования
"""

from typing import Optional
from datetime import datetime


class User:
    """Модель пользователя"""
    
    def __init__(self, email: str, first_name: str, last_name: str, 
                 role: str = "customer", status: str = "active") -> None:
        self.id: Optional[int] = None  # Будет установлен при создании в БД
        self.email: str = email
        self.first_name: str = first_name
        self.last_name: str = last_name
        self.role: str = role  # customer, admin, manager
        self.status: str = status  # active, inactive, blocked
        self.created_at: Optional[datetime] = None  # Будет установлен при создании в БД
    
    def __repr__(self) -> str:
        return f"User(id={self.id}, email='{self.email}', name='{self.first_name} {self.last_name}')"

