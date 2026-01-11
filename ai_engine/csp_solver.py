from typing import List, Dict, Any, Optional
from datetime import time
import random

from extensions import db
from models.academic import Batch, Section, Course, Teacher
from models.university import Room, University


def build_initial_csp_solution(batch) -> List[Dict[str, Any]]:
    """Build an initial timetable using CSP/backtracking with hard constraints.

    Returns a list of class assignments, each as a dict with:
    {
        "section_id": int,
        "course_id": int,
        "teacher_id": int,
        "room_id": int,
        "day_of_week": str,
        "start_time": str,
        "end_time": str,
        "is_lab": bool,
    }
    """
    
    # Get all sections for this batch
    sections = Section.query.filter_by(batch_id=batch.id).all()
    if not sections:
        return []
    
    # Get all courses for the program
    courses = Course.query.filter_by(program_id=batch.program_id).all()
    if not courses:
        return []
    
    # Get available rooms
    uni = University.query.first()
    if not uni:
        return []
    
    # Get rooms through buildings
    from models.university import Building
    buildings = Building.query.filter_by(university_id=uni.id).all()
    building_ids = [b.id for b in buildings]
    rooms = Room.query.filter(Room.building_id.in_(building_ids)).all() if building_ids else []
    
    # Get available teachers
    teachers = Teacher.query.all()
    
    # Define time slots (standard slots)
    time_slots = [
        {"start": time(8, 30), "end": time(9, 55), "day": None},
        {"start": time(9, 55), "end": time(11, 20), "day": None},
        {"start": time(11, 20), "end": time(12, 45), "day": None},
        {"start": time(13, 40), "end": time(15, 5), "day": None},
        {"start": time(15, 5), "end": time(16, 30), "day": None},
    ]
    
    days = ["MON", "TUE", "WED", "THU", "FRI"]
    
    # Generate all possible time slots
    all_slots = []
    for day in days:
        for slot in time_slots:
            all_slots.append({
                "day": day,
                "start": slot["start"],
                "end": slot["end"]
            })
    
    # Create assignments list
    assignments = []
    
    # Track usage for conflict checking
    teacher_schedule = {}  # {(teacher_id, day, start_time): True}
    room_schedule = {}     # {(room_id, day, start_time): True}
    section_schedule = {}  # {(section_id, day, start_time): True}
    teacher_load = {}      # {teacher_id: count}
    
    # For each section, assign courses
    for section in sections:
        # Get courses for this section (simplified - assign all program courses)
        section_courses = courses
        
        for course in section_courses:
            # Find suitable teacher
            suitable_teachers = _find_suitable_teachers(course, teachers, teacher_load)
            
            if not suitable_teachers:
                continue  # Skip if no teacher available
            
            # Find suitable room
            suitable_rooms = _find_suitable_rooms(
                course, rooms, section.student_count or 50
            )
            
            if not suitable_rooms:
                continue  # Skip if no room available
            
            # Try to assign time slot
            assigned = False
            random.shuffle(all_slots)
            
            for slot in all_slots:
                teacher = random.choice(suitable_teachers)
                room = random.choice(suitable_rooms)
                
                # Check hard constraints
                if _check_hard_constraints(
                    teacher.id, room.id, section.id,
                    slot["day"], slot["start"],
                    teacher_schedule, room_schedule, section_schedule
                ):
                    # Create assignment
                    assignment = {
                        "section_id": section.id,
                        "course_id": course.id,
                        "teacher_id": teacher.id,
                        "room_id": room.id,
                        "day_of_week": slot["day"],
                        "start_time": slot["start"].strftime("%H:%M:%S"),
                        "end_time": slot["end"].strftime("%H:%M:%S"),
                        "is_lab": course.is_lab or (course.course_type == "LAB")
                    }
                    assignments.append(assignment)
                    
                    # Update tracking
                    key = (teacher.id, slot["day"], slot["start"])
                    teacher_schedule[key] = True
                    
                    key = (room.id, slot["day"], slot["start"])
                    room_schedule[key] = True
                    
                    key = (section.id, slot["day"], slot["start"])
                    section_schedule[key] = True
                    
                    teacher_load[teacher.id] = teacher_load.get(teacher.id, 0) + 1
                    
                    assigned = True
                    break
            
            if not assigned:
                # Try with different teacher/room combinations
                for teacher in suitable_teachers:
                    for room in suitable_rooms:
                        for slot in all_slots:
                            if _check_hard_constraints(
                                teacher.id, room.id, section.id,
                                slot["day"], slot["start"],
                                teacher_schedule, room_schedule, section_schedule
                            ):
                                assignment = {
                                    "section_id": section.id,
                                    "course_id": course.id,
                                    "teacher_id": teacher.id,
                                    "room_id": room.id,
                                    "day_of_week": slot["day"],
                                    "start_time": slot["start"].strftime("%H:%M:%S"),
                                    "end_time": slot["end"].strftime("%H:%M:%S"),
                                    "is_lab": course.is_lab or (course.course_type == "LAB")
                                }
                                assignments.append(assignment)
                                
                                key = (teacher.id, slot["day"], slot["start"])
                                teacher_schedule[key] = True
                                
                                key = (room.id, slot["day"], slot["start"])
                                room_schedule[key] = True
                                
                                key = (section.id, slot["day"], slot["start"])
                                section_schedule[key] = True
                                
                                teacher_load[teacher.id] = teacher_load.get(teacher.id, 0) + 1
                                assigned = True
                                break
                        if assigned:
                            break
                    if assigned:
                        break
    
    return assignments


def _find_suitable_teachers(course: Course, teachers: List[Teacher], teacher_load: Dict) -> List[Teacher]:
    """Find teachers suitable for teaching a course."""
    suitable = []
    
    for teacher in teachers:
        # Check if teacher is from same department (simplified qualification check)
        if teacher.department_id == course.program.department_id:
            # Check max load
            current_load = teacher_load.get(teacher.id, 0)
            max_load = teacher.max_weekly_load or 20
            if current_load < max_load:
                suitable.append(teacher)
    
    return suitable if suitable else teachers  # Fallback to all teachers


def _find_suitable_rooms(course: Course, rooms: List[Room], student_count: int) -> List[Room]:
    """Find rooms suitable for a course."""
    suitable = []
    
    for room in rooms:
        # Check room type matches course type
        if course.course_type == "LAB" and room.room_type != "LAB":
            continue
        if course.course_type == "THEORY" and room.room_type != "THEORY":
            continue
        
        # Check capacity
        if room.capacity >= student_count:
            suitable.append(room)
    
    return suitable


def _check_hard_constraints(
    teacher_id: int,
    room_id: int,
    section_id: int,
    day: str,
    start_time: time,
    teacher_schedule: Dict,
    room_schedule: Dict,
    section_schedule: Dict
) -> bool:
    """Check if assignment violates hard constraints."""
    
    # Check teacher not double-booked
    key = (teacher_id, day, start_time)
    if key in teacher_schedule:
        return False
    
    # Check room not double-booked
    key = (room_id, day, start_time)
    if key in room_schedule:
        return False
    
    # Check section not double-booked
    key = (section_id, day, start_time)
    if key in section_schedule:
        return False
    
    return True
