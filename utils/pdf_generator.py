import os

from models.academic import Teacher
from models.university import Room
from models.schedule import TimetableEntry


def generate_section_timetable_pdf(section_id: int) -> str:
    """Generate a simple text-based PDF for a section timetable and return file path.

    This remains a lightweight placeholder that writes plain text into a .pdf file.
    """

    dummy_path = os.path.abspath(f"section_{section_id}_timetable.pdf")
    with open(dummy_path, "w", encoding="utf-8") as f:
        f.write(f"Timetable for section {section_id}\n\n")
        entries = (
            TimetableEntry.query.filter_by(section_id=section_id)
            .order_by(TimetableEntry.day_of_week, TimetableEntry.start_time)
            .all()
        )
        for e in entries:
            line = (
                f"{e.day_of_week} {e.start_time.strftime('%H:%M')}-{e.end_time.strftime('%H:%M')} - "
                f"{e.course.code} {e.course.name} / {e.teacher.full_name} / "
                f"{e.room.building.code}-{e.room.room_number}\n"
            )
            f.write(line)
    return dummy_path


def generate_teacher_report_pdf() -> str:
    """Generate a simple teacher schedule report as a text-based PDF file."""
    path = os.path.abspath("teacher_report.pdf")
    with open(path, "w", encoding="utf-8") as f:
        f.write("Teacher Schedule Report\n\n")
        teachers = Teacher.query.order_by(Teacher.full_name).all()
        for t in teachers:
            f.write(f"Teacher: {t.full_name} ({t.department.code})\n")
            entries = (
                TimetableEntry.query.filter_by(teacher_id=t.id)
                .order_by(TimetableEntry.day_of_week, TimetableEntry.start_time)
                .all()
            )
            if not entries:
                f.write("  No scheduled classes\n\n")
                continue
            for e in entries:
                f.write(
                    f"  {e.day_of_week} {e.start_time.strftime('%H:%M')}-{e.end_time.strftime('%H:%M')} - "
                    f"{e.course.code} {e.course.name} / {e.room.building.code}-{e.room.room_number}\n"
                )
            f.write("\n")
    return path


def generate_room_report_pdf() -> str:
    """Generate a simple room utilization report as a text-based PDF file."""
    path = os.path.abspath("room_report.pdf")
    with open(path, "w", encoding="utf-8") as f:
        f.write("Room Utilization Report\n\n")
        rooms = Room.query.order_by(Room.id).all()
        for r in rooms:
            f.write(f"Room: {r.building.code}-{r.room_number} (capacity {r.capacity})\n")
            entries = (
                TimetableEntry.query.filter_by(room_id=r.id)
                .order_by(TimetableEntry.day_of_week, TimetableEntry.start_time)
                .all()
            )
            if not entries:
                f.write("  No scheduled classes\n\n")
                continue
            for e in entries:
                f.write(
                    f"  {e.day_of_week} {e.start_time.strftime('%H:%M')}-{e.end_time.strftime('%H:%M')} - "
                    f"{e.course.code} {e.course.name} / {e.teacher.full_name}\n"
                )
            f.write("\n")
    return path
