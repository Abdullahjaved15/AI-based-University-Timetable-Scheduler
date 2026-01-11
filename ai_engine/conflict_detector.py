from typing import List, Dict, Any
from datetime import time, datetime


def detect_conflicts(timetable: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Detect conflicts in a timetable structure.

    Each conflict can be represented as:
    {"type": str, "message": str, "entries": [class_ids...], "severity": str}
    """
    
    conflicts = []
    
    if not timetable:
        return conflicts
    
    # Convert time strings to time objects for comparison
    timetable_with_times = []
    for entry in timetable:
        entry_copy = entry.copy()
        if isinstance(entry.get("start_time"), str):
            entry_copy["start_time_obj"] = _parse_time(entry["start_time"])
            entry_copy["end_time_obj"] = _parse_time(entry["end_time"])
        else:
            entry_copy["start_time_obj"] = entry.get("start_time")
            entry_copy["end_time_obj"] = entry.get("end_time")
        timetable_with_times.append(entry_copy)
    
    # Check teacher conflicts
    teacher_conflicts = _check_teacher_conflicts(timetable_with_times)
    conflicts.extend(teacher_conflicts)
    
    # Check room conflicts
    room_conflicts = _check_room_conflicts(timetable_with_times)
    conflicts.extend(room_conflicts)
    
    # Check section conflicts
    section_conflicts = _check_section_conflicts(timetable_with_times)
    conflicts.extend(section_conflicts)
    
    # Check room capacity
    capacity_conflicts = _check_capacity_conflicts(timetable_with_times)
    conflicts.extend(capacity_conflicts)
    
    # Check lab room assignment
    lab_conflicts = _check_lab_room_conflicts(timetable_with_times)
    conflicts.extend(lab_conflicts)
    
    return conflicts


def _parse_time(time_str: str) -> time:
    """Parse time string to time object."""
    try:
        if isinstance(time_str, time):
            return time_str
        parts = time_str.split(":")
        return time(int(parts[0]), int(parts[1]), int(parts[2]) if len(parts) > 2 else 0)
    except:
        return time(0, 0)


def _times_overlap(start1: time, end1: time, start2: time, end2: time) -> bool:
    """Check if two time ranges overlap."""
    return not (end1 <= start2 or end2 <= start1)


def _check_teacher_conflicts(timetable: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Check for teacher double-booking conflicts."""
    conflicts = []
    teacher_schedule = {}
    
    for i, entry in enumerate(timetable):
        teacher_id = entry.get("teacher_id")
        day = entry.get("day_of_week")
        start = entry.get("start_time_obj")
        end = entry.get("end_time_obj")
        
        if not all([teacher_id, day, start, end]):
            continue
        
        key = (teacher_id, day)
        if key not in teacher_schedule:
            teacher_schedule[key] = []
        
        # Check for overlaps with existing entries
        for existing_start, existing_end, entry_idx in teacher_schedule[key]:
            if _times_overlap(start, end, existing_start, existing_end):
                conflicts.append({
                    "type": "teacher_double_booked",
                    "severity": "high",
                    "message": f"Teacher {teacher_id} is scheduled for two classes simultaneously on {day}",
                    "entries": [entry_idx, i],
                    "teacher_id": teacher_id,
                    "day": day
                })
        
        teacher_schedule[key].append((start, end, i))
    
    return conflicts


def _check_room_conflicts(timetable: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Check for room double-booking conflicts."""
    conflicts = []
    room_schedule = {}
    
    for i, entry in enumerate(timetable):
        room_id = entry.get("room_id")
        day = entry.get("day_of_week")
        start = entry.get("start_time_obj")
        end = entry.get("end_time_obj")
        
        if not all([room_id, day, start, end]):
            continue
        
        key = (room_id, day)
        if key not in room_schedule:
            room_schedule[key] = []
        
        # Check for overlaps
        for existing_start, existing_end, entry_idx in room_schedule[key]:
            if _times_overlap(start, end, existing_start, existing_end):
                conflicts.append({
                    "type": "room_double_booked",
                    "severity": "high",
                    "message": f"Room {room_id} is scheduled for two classes simultaneously on {day}",
                    "entries": [entry_idx, i],
                    "room_id": room_id,
                    "day": day
                })
        
        room_schedule[key].append((start, end, i))
    
    return conflicts


def _check_section_conflicts(timetable: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Check for section double-booking conflicts."""
    conflicts = []
    section_schedule = {}
    
    for i, entry in enumerate(timetable):
        section_id = entry.get("section_id")
        day = entry.get("day_of_week")
        start = entry.get("start_time_obj")
        end = entry.get("end_time_obj")
        
        if not all([section_id, day, start, end]):
            continue
        
        key = (section_id, day)
        if key not in section_schedule:
            section_schedule[key] = []
        
        # Check for overlaps
        for existing_start, existing_end, entry_idx in section_schedule[key]:
            if _times_overlap(start, end, existing_start, existing_end):
                conflicts.append({
                    "type": "section_double_booked",
                    "severity": "high",
                    "message": f"Section {section_id} is scheduled for two classes simultaneously on {day}",
                    "entries": [entry_idx, i],
                    "section_id": section_id,
                    "day": day
                })
        
        section_schedule[key].append((start, end, i))
    
    return conflicts


def _check_capacity_conflicts(timetable: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Check for room capacity violations."""
    conflicts = []
    try:
        from models.academic import Section
        from models.university import Room
        for i, entry in enumerate(timetable):
            section_id = entry.get("section_id")
            room_id = entry.get("room_id")
            if not section_id or not room_id:
                continue
            section = Section.query.get(section_id)
            room = Room.query.get(room_id)
            if not section or not room:
                continue
            count = getattr(section, "student_count", None)
            capacity = getattr(room, "capacity", None)
            if count and capacity and count > capacity:
                conflicts.append({
                    "type": "room_capacity_exceeded",
                    "severity": "medium",
                    "message": f"Section {section_id} has {count} students but room {room_id} capacity is {capacity}",
                    "entries": [i],
                    "section_id": section_id,
                    "room_id": room_id
                })
    except Exception:
        pass
    return conflicts


def _check_lab_room_conflicts(timetable: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Check if lab courses are assigned to lab rooms."""
    conflicts = []
    try:
        from models.university import Room
        for i, entry in enumerate(timetable):
            is_lab = bool(entry.get("is_lab"))
            room_id = entry.get("room_id")
            if not room_id:
                continue
            room = Room.query.get(room_id)
            if not room:
                continue
            room_type = getattr(room, "room_type", None)
            if is_lab and room_type != "LAB":
                conflicts.append({
                    "type": "lab_not_in_lab_room",
                    "severity": "high",
                    "message": f"Lab class scheduled in non-lab room {room_id}",
                    "entries": [i],
                    "room_id": room_id
                })
    except Exception:
        pass
    return conflicts
