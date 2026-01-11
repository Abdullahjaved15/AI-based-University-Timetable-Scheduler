from typing import List

from models.schedule import TimetableEntry


def no_time_conflict(entry1: TimetableEntry, entry2: TimetableEntry) -> bool:
    same_day = entry1.day_of_week == entry2.day_of_week
    overlap = not (
        entry1.end_time <= entry2.start_time
        or entry2.end_time <= entry1.start_time
    )
    return not (same_day and overlap)


def validate_timetable(entries: List[TimetableEntry]) -> bool:
    """Basic validation: no overlapping entries for same section, teacher, or room."""

    for i, e1 in enumerate(entries):
        for e2 in entries[i + 1 :]:
            if not no_time_conflict(e1, e2):
                if (
                    e1.section_id == e2.section_id
                    or e1.teacher_id == e2.teacher_id
                    or e1.room_id == e2.room_id
                ):
                    return False
    return True
