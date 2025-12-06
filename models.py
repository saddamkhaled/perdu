# models.py
from dataclasses import dataclass
from typing import Optional


@dataclass
class Person:
    id: Optional[int]
    first_name: str
    last_name: str
    date_missing: str # format YYYY-MM-DD
    location: Optional[str] = ''
    status: Optional[str] = 'Disparu'
    contact: Optional[str] = ''
    notes: Optional[str] = ''
    photo_path: Optional[str] = None