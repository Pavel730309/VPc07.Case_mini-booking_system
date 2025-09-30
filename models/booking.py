"""
Модель бронирования для системы бронирования
"""

from typing import Optional
from datetime import date, time


class Booking:
    """Модель бронирования"""
    
    def __init__(self, user_id: int, table_id: int, booking_date: date, 
                 time_start: time, time_end: time, guest_count: int, 
                 status: str = "confirmed") -> None:
        self.id: Optional[int] = None  # Будет установлен при создании в БД
        self.user_id: int = user_id
        self.table_id: int = table_id
        self.date: date = booking_date
        self.time_start: time = time_start
        self.time_end: time = time_end
        self.guest_count: int = guest_count
        self.status: str = status  # confirmed, cancelled, completed
    
    def __repr__(self) -> str:
        return f"Booking(id={self.id}, user_id={self.user_id}, table_id={self.table_id}, date={self.date}, time={self.time_start}-{self.time_end})"

