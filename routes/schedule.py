from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required

from models.academic import Section, Department
from models.schedule import TimetableEntry, ExamSchedule
from models.university import Room
from models.academic import Teacher, Course
from models.student import Student, StudentEnrollment
from utils.auth import require_admin


schedule_bp = Blueprint("schedule", __name__, template_folder="../templates/schedule")


@schedule_bp.route("/generator")
@login_required
def generator():
    require_admin()
    departments = Department.query.all()
    return render_template("schedule/generator.html", departments=departments)


@schedule_bp.route("/viewer")
@login_required
def viewer():
    view_type = request.args.get("type", "section")
    sections = Section.query.all()
    teachers = Teacher.query.all()
    rooms = Room.query.all()
    students = Student.query.all()
    
    return render_template(
        "schedule/viewer.html",
        view_type=view_type,
        sections=sections,
        teachers=teachers,
        rooms=rooms,
        students=students,
    )


@schedule_bp.route("/section/<int:section_id>")
@login_required
def section_view(section_id):
    section = Section.query.get_or_404(section_id)
    entries = (
        TimetableEntry.query.filter_by(section_id=section.id)
        .order_by(TimetableEntry.day_of_week, TimetableEntry.start_time)
        .all()
    )
    return render_template("schedule/section_view.html", section=section, entries=entries)


@schedule_bp.route("/teacher/<int:teacher_id>")
@login_required
def teacher_view(teacher_id):
    teacher = Teacher.query.get_or_404(teacher_id)
    entries = (
        TimetableEntry.query.filter_by(teacher_id=teacher.id)
        .order_by(TimetableEntry.day_of_week, TimetableEntry.start_time)
        .all()
    )
    return render_template("schedule/teacher_view.html", teacher=teacher, entries=entries)


@schedule_bp.route("/room/<int:room_id>")
@login_required
def room_view(room_id):
    room = Room.query.get_or_404(room_id)
    entries = (
        TimetableEntry.query.filter_by(room_id=room.id)
        .order_by(TimetableEntry.day_of_week, TimetableEntry.start_time)
        .all()
    )
    return render_template("schedule/room_view.html", room=room, entries=entries)


@schedule_bp.route("/student/<int:student_id>")
@login_required
def student_view(student_id):
    """Backlog-aware personal timetable for a student in the main app.

    Uses StudentEnrollment records to merge regular + repeat/dropped_retake
    courses and highlight any time conflicts.
    """
    student = Student.query.get_or_404(student_id)
    enrollments = StudentEnrollment.query.filter_by(student_id=student.id).all()

    # Build per-student timetable rows from TimetableEntry
    timetable = []
    slot_index_map = {}  # (day, start, end) -> indices

    for enrollment in enrollments:
        # Find timetable entries for this course (and section if specified)
        query = TimetableEntry.query.filter_by(course_id=enrollment.course_id)
        if enrollment.section_id:
            query = query.filter_by(section_id=enrollment.section_id)
        class_entries = query.all()

        for entry in class_entries:
            day = entry.day_of_week
            start = entry.start_time
            end = entry.end_time

            etype = (enrollment.enrollment_type or "REGULAR").upper()
            is_backlog = etype in {"REPEAT", "DROPPED_RETAKE"}

            row = {
                "course_code": entry.course.code,
                "course_name": entry.course.name,
                "day": day,
                "time": f"{start.strftime('%H:%M')} - {end.strftime('%H:%M')}",
                "room": f"{entry.room.building.code}-{entry.room.room_number}",
                "teacher": entry.teacher.full_name,
                "enrollment_type": etype,
                "is_backlog": is_backlog,
                "has_conflict": False,
            }

            idx = len(timetable)
            timetable.append(row)

            slot_key = (day, start, end)
            slot_index_map.setdefault(slot_key, []).append(idx)

    # Mark conflicts (any slot shared by more than one class)
    total_conflicts = 0
    for indices in slot_index_map.values():
        if len(indices) > 1:
            total_conflicts += 1
            for i in indices:
                timetable[i]["has_conflict"] = True

    stats = {
        "total_courses": len(timetable),
        "regular_count": sum(1 for t in timetable if not t["is_backlog"]),
        "backlog_count": sum(1 for t in timetable if t["is_backlog"]),
        "conflict_slots": total_conflicts,
    }

    return render_template(
        "schedule/student_view.html",
        student=student,
        timetable=timetable,
        stats=stats,
    )


@schedule_bp.route("/exams", methods=["GET", "POST"])
@login_required
def exams():
    """Exam scheduling page with basic conflict-aware creation.

    Admins can view existing exams and create new ones. When creating an exam,
    we check for simple room and invigilator conflicts on the same date/time.
    """
    require_admin()

    if request.method == "POST":
        course_id = request.form.get("course_id", type=int)
        room_id = request.form.get("room_id", type=int)
        exam_type = request.form.get("exam_type")
        date_str = request.form.get("date")
        start_str = request.form.get("start_time")
        end_str = request.form.get("end_time")
        invigilator_id = request.form.get("invigilator_id", type=int)

        from datetime import datetime

        if not (course_id and room_id and exam_type and date_str and start_str and end_str):
            flash("All fields except invigilator are required", "danger")
            return redirect(url_for("schedule.exams"))

        try:
            exam_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            start_time = datetime.strptime(start_str, "%H:%M").time()
            end_time = datetime.strptime(end_str, "%H:%M").time()
        except ValueError:
            flash("Invalid date or time format", "danger")
            return redirect(url_for("schedule.exams"))

        # Basic conflict checking on same date
        def overlaps(a_start, a_end, b_start, b_end):
            return not (a_end <= b_start or b_end <= a_start)

        conflicts = []
        existing = ExamSchedule.query.filter_by(date=exam_date).all()
        for ex in existing:
            if overlaps(start_time, end_time, ex.start_time, ex.end_time):
                if ex.room_id == room_id:
                    conflicts.append(
                        f"Room conflict with {ex.course.code} in {ex.room.building.code}-{ex.room.room_number}"
                    )
                if invigilator_id and ex.invigilator_id == invigilator_id:
                    conflicts.append(
                        f"Invigilator conflict for {ex.course.code} (teacher already assigned)"
                    )

        if conflicts:
            flash("; ".join(conflicts), "danger")
            return redirect(url_for("schedule.exams"))

        exam = ExamSchedule(
            course_id=course_id,
            room_id=room_id,
            date=exam_date,
            start_time=start_time,
            end_time=end_time,
            exam_type=exam_type,
            invigilator_id=invigilator_id or None,
        )
        from extensions import db

        db.session.add(exam)
        db.session.commit()
        flash("Exam scheduled successfully", "success")
        return redirect(url_for("schedule.exams"))

    exams = ExamSchedule.query.order_by(ExamSchedule.date, ExamSchedule.start_time).all()
    courses = Course.query.order_by(Course.code).all()
    rooms = Room.query.all()
    teachers = Teacher.query.all()
    return render_template(
        "schedule/exams.html",
        exams=exams,
        courses=courses,
        rooms=rooms,
        teachers=teachers,
    )
