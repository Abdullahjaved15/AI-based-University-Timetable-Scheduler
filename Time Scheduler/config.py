import os
from datetime import time

class Config:
    SECRET_KEY = 'your-secret-key-here'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///university.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

# Default time slots
DEFAULT_TIME_SLOTS = [
    {"day": "Monday", "start": time(8, 0), "end": time(9, 0)},
    {"day": "Monday", "start": time(9, 0), "end": time(10, 0)},
    {"day": "Monday", "start": time(10, 0), "end": time(11, 0)},
    {"day": "Monday", "start": time(11, 0), "end": time(12, 0)},
    # ... Add all time slots
]