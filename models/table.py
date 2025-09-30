"""
Модель стола для системы бронирования
"""

from typing import Optional


class Table:
    """Модель стола"""
    
    def __init__(self, number: str, capacity: int, location: str, status: str = "available") -> None:
        self.id: Optional[int] = None  # Будет установлен при создании в БД
        self.number: str = number
        self.capacity: int = capacity
        self.location: str = location  # hall, terrace, vip_room
        self.status: str = status  # available, occupied, maintenance
    
    def __repr__(self) -> str:
        return f"Table(id={self.id}, number='{self.number}', capacity={self.capacity}, location='{self.location}')"

