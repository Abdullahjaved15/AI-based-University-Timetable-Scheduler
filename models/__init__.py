from extensions import db

# Import models so that they are registered with SQLAlchemy
from .university import University, Building, Room
from .academic import Department, Program, Batch, Section, Course, Teacher
from .schedule import TimetableEntry, ExamSchedule
from .user import User, AuditLog
from .student import Student, StudentEnrollment

__all__ = [
    "db",
    "University",
    "Building",
    "Room",
    "Department",
    "Program",
    "Batch",
    "Section",
    "Course",
    "Teacher",
    "TimetableEntry",
    "ExamSchedule",
    "User",
    "AuditLog",
    "Student",
    "StudentEnrollment",
]
