import csv
import io
from typing import List
from werkzeug.datastructures import FileStorage

from extensions import db
from models.academic import Course, Teacher, Program, Department
from models.university import Room, Building


def import_courses_from_csv(file: FileStorage, program_id: int | None = None):
    """Import courses from CSV file.
    
    Expected format (simplified when program_id provided):
    - Code, Name, Credits, Type, Semester
    If program_id is None, falls back to legacy format requiring Program Code.
    """
    try:
        # Decode with BOM-tolerant codec to avoid header mismatch issues
        stream = io.StringIO(file.stream.read().decode("utf-8-sig"), newline=None)
        csv_reader = csv.DictReader(stream)
        
        courses_added = 0
        errors = []
        
        for row_num, row in enumerate(csv_reader, start=2):
            try:
                code = row.get('Code', '').strip()
                name = row.get('Name', '').strip()
                credits = (row.get('Credits') or row.get('Credit Hours') or '').strip()
                raw_type = (row.get('Type') or '').strip().upper()
                # Normalize common synonyms to our domain values
                if raw_type in ('LAB', 'PRACTICAL'):
                    course_type = 'LAB'
                else:
                    # Treat CORE/ELECTIVE/THEORY as THEORY
                    course_type = 'THEORY'
                program_code = (row.get('Program Code') or row.get('Program') or row.get('ProgramCode') or '').strip()
                semester = (row.get('Semester') or '').strip()
                
                if not code or not name:
                    errors.append(f"Row {row_num}: Missing required fields")
                    continue
                
                # Determine program
                program = None
                if program_id:
                    program = Program.query.get(program_id)
                    if not program:
                        errors.append(f"Row {row_num}: Provided program_id not found")
                        continue
                else:
                    if not program_code:
                        errors.append(f"Row {row_num}: Program Code missing and no program selected")
                        continue
                    program = Program.query.filter_by(code=program_code).first()
                    if not program:
                        errors.append(f"Row {row_num}: Program '{program_code}' not found")
                        continue
                
                # Create course
                course = Course(
                    program_id=program.id,
                    code=code,
                    name=name,
                    credit_hours=int(credits) if credits.isdigit() else None,
                    course_type=course_type,
                    semester=int(semester) if semester.isdigit() else None,
                    is_lab=(course_type == 'LAB')
                )
                db.session.add(course)
                courses_added += 1
                
            except Exception as e:
                errors.append(f"Row {row_num}: {str(e)}")
        
        db.session.commit()
        return {
            'success': True,
            'added': courses_added,
            'errors': errors
        }
    except Exception as e:
        db.session.rollback()
        return {
            'success': False,
            'error': str(e)
        }


def import_teachers_from_csv(file: FileStorage, department_id: int | None = None):
    """Import teachers from CSV file.
    
    Expected format (simplified when department_id provided):
    - Name, Employee ID, Email, Designation, Qualifications
    If department_id is None, falls back to legacy format requiring Department Code.
    """
    try:
        stream = io.StringIO(file.stream.read().decode("utf-8-sig"), newline=None)
        csv_reader = csv.DictReader(stream)
        
        teachers_added = 0
        errors = []
        
        for row_num, row in enumerate(csv_reader, start=2):
            try:
                name = row.get('Name', '').strip()
                employee_id = row.get('Employee ID', '').strip()
                email = row.get('Email', '').strip()
                dept_code = row.get('Department Code', '').strip()
                designation = row.get('Designation', '').strip()
                qualifications = row.get('Qualifications', '').strip()
                
                if not name or not employee_id or not email:
                    errors.append(f"Row {row_num}: Missing required fields")
                    continue
                
                # Determine department
                if department_id:
                    department = Department.query.get(department_id)
                    if not department:
                        errors.append(f"Row {row_num}: Provided department_id not found")
                        continue
                else:
                    if not dept_code:
                        errors.append(f"Row {row_num}: Department Code missing and no department selected")
                        continue
                    department = Department.query.filter_by(code=dept_code).first()
                    if not department:
                        errors.append(f"Row {row_num}: Department '{dept_code}' not found")
                        continue
                
                # Check if teacher already exists
                existing = Teacher.query.filter_by(employee_id=employee_id).first()
                if existing:
                    errors.append(f"Row {row_num}: Teacher with ID '{employee_id}' already exists")
                    continue
                
                # Create teacher
                teacher = Teacher(
                    department_id=department.id,
                    full_name=name,
                    employee_id=employee_id,
                    email=email,
                    designation=designation or None,
                    qualifications=qualifications or None
                )
                db.session.add(teacher)
                teachers_added += 1
                
            except Exception as e:
                errors.append(f"Row {row_num}: {str(e)}")
        
        db.session.commit()
        return {
            'success': True,
            'added': teachers_added,
            'errors': errors
        }
    except Exception as e:
        db.session.rollback()
        return {
            'success': False,
            'error': str(e)
        }


def import_rooms_from_csv(file: FileStorage, building_id: int | None = None):
    """Import rooms from CSV file.
    
    Expected format (simplified when building_id provided):
    - Room Number, Capacity, Type, Equipment
    If building_id is None, falls back to legacy format requiring Building Code.
    """
    try:
        stream = io.StringIO(file.stream.read().decode("utf-8-sig"), newline=None)
        csv_reader = csv.DictReader(stream)
        
        rooms_added = 0
        errors = []
        
        for row_num, row in enumerate(csv_reader, start=2):
            try:
                building_code = row.get('Building Code', '').strip()
                room_number = row.get('Room Number', '').strip()
                capacity = row.get('Capacity', '').strip()
                room_type = row.get('Type', 'THEORY').strip().upper()
                equipment = row.get('Equipment', '').strip()
                
                if not room_number or not capacity:
                    errors.append(f"Row {row_num}: Missing required fields")
                    continue
                
                # Determine building
                if building_id:
                    building = Building.query.get(building_id)
                    if not building:
                        errors.append(f"Row {row_num}: Provided building_id not found")
                        continue
                else:
                    if not building_code:
                        errors.append(f"Row {row_num}: Building Code missing and no building selected")
                        continue
                    building = Building.query.filter_by(code=building_code).first()
                    if not building:
                        errors.append(f"Row {row_num}: Building '{building_code}' not found")
                        continue
                
                # Create room
                room = Room(
                    building_id=building.id,
                    room_number=room_number,
                    capacity=int(capacity) if capacity.isdigit() else 0,
                    room_type=room_type if room_type in ['THEORY', 'LAB'] else 'THEORY',
                    equipment=equipment or None
                )
                db.session.add(room)
                rooms_added += 1
                
            except Exception as e:
                errors.append(f"Row {row_num}: {str(e)}")
        
        db.session.commit()
        return {
            'success': True,
            'added': rooms_added,
            'errors': errors
        }
    except Exception as e:
        db.session.rollback()
        return {
            'success': False,
            'error': str(e)
        }
