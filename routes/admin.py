from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required

from extensions import db
from models.university import University, Building, Room
from models.academic import Department, Program, Batch, Section, Course, Teacher
from utils.auth import require_admin


admin_bp = Blueprint("admin", __name__, template_folder="../templates/admin")


@admin_bp.route("/university", methods=["GET", "POST"])
@login_required
def university_setup():
    require_admin()
    uni = University.query.first()
    
    if request.method == "POST":
        name = request.form.get("name")
        total_capacity = request.form.get("total_student_capacity")
        academic_year_start = request.form.get("academic_year_start")
        academic_year_end = request.form.get("academic_year_end")
        working_days = ",".join(request.form.getlist("working_days"))
        
        if not uni:
            uni = University(
                name=name,
                total_student_capacity=int(total_capacity) if total_capacity else None,
                academic_year_start=academic_year_start if academic_year_start else None,
                academic_year_end=academic_year_end if academic_year_end else None,
                working_days=working_days
            )
            db.session.add(uni)
        else:
            uni.name = name
            if total_capacity:
                uni.total_student_capacity = int(total_capacity)
            if academic_year_start:
                uni.academic_year_start = academic_year_start
            if academic_year_end:
                uni.academic_year_end = academic_year_end
            if working_days:
                uni.working_days = working_days
        
        db.session.commit()
        flash("University settings saved successfully", "success")
        return redirect(url_for("admin.university_setup"))

    return render_template("admin/university_setup.html", university=uni)


@admin_bp.route("/buildings", methods=["GET", "POST"])
@login_required
def buildings():
    require_admin()
    uni = University.query.first()
    if not uni:
        flash("Please setup university first", "danger")
        return redirect(url_for("admin.university_setup"))
    
    if request.method == "POST":
        action = request.form.get("action")
        
        if action == "add_building":
            name = request.form.get("building_name")
            code = request.form.get("building_code")
            floor_count = request.form.get("floor_count")
            
            building = Building(
                university_id=uni.id,
                name=name,
                code=code,
                floor_count=int(floor_count) if floor_count else None
            )
            db.session.add(building)
            db.session.commit()
            flash("Building added successfully", "success")
        
        elif action == "add_room":
            building_id = request.form.get("building_id")
            room_number = request.form.get("room_number")
            capacity = request.form.get("capacity")
            room_type = request.form.get("room_type")
            equipment = request.form.get("equipment")
            special_features = request.form.get("special_features")
            
            room = Room(
                building_id=int(building_id),
                room_number=room_number,
                capacity=int(capacity),
                room_type=room_type,
                equipment=equipment,
                special_features=special_features
            )
            db.session.add(room)
            db.session.commit()
            flash("Room added successfully", "success")
        
        return redirect(url_for("admin.buildings"))
    
    buildings = Building.query.filter_by(university_id=uni.id).all()
    return render_template("admin/buildings.html", buildings=buildings, university=uni)


@admin_bp.route("/buildings/<int:building_id>/delete", methods=["POST"])
@login_required
def delete_building(building_id):
    require_admin()
    building = Building.query.get_or_404(building_id)
    try:
        db.session.delete(building)
        db.session.commit()
        flash("Building deleted successfully", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Failed to delete building: {str(e)}", "danger")
    return redirect(url_for("admin.buildings"))


@admin_bp.route("/departments", methods=["GET", "POST"])
@login_required
def departments():
    require_admin()
    uni = University.query.first()
    if not uni:
        flash("Please setup university first", "danger")
        return redirect(url_for("admin.university_setup"))
    
    if request.method == "POST":
        name = request.form.get("name")
        code = request.form.get("code")
        head_of_department = request.form.get("head_of_department")
        total_faculty_count = request.form.get("total_faculty_count")
        
        dept = Department(
            university_id=uni.id,
            name=name,
            code=code,
            head_of_department=head_of_department,
            total_faculty_count=int(total_faculty_count) if total_faculty_count else None
        )
        db.session.add(dept)
        db.session.commit()
        flash("Department added successfully", "success")
        return redirect(url_for("admin.departments"))

    departments = Department.query.filter_by(university_id=uni.id).all()
    return render_template("admin/departments.html", departments=departments)


@admin_bp.route("/departments/<int:department_id>/delete", methods=["POST"])
@login_required
def delete_department(department_id):
    require_admin()
    dept = Department.query.get_or_404(department_id)
    try:
        db.session.delete(dept)
        db.session.commit()
        flash("Department deleted successfully", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Failed to delete department: {str(e)}", "danger")
    return redirect(url_for("admin.departments"))


@admin_bp.route("/programs", methods=["GET", "POST"])
@login_required
def programs():
    require_admin()
    uni = University.query.first()
    departments = Department.query.filter_by(university_id=uni.id).all() if uni else []
    
    if request.method == "POST":
        action = request.form.get("action")
        
        if action == "add_program":
            department_id = request.form.get("department_id")
            name = request.form.get("program_name")
            code = request.form.get("program_code")
            duration_years = request.form.get("duration_years")
            total_credits = request.form.get("total_credits")
            
            program = Program(
                department_id=int(department_id),
                name=name,
                code=code,
                duration_years=int(duration_years) if duration_years else None,
                total_credits=int(total_credits) if total_credits else None
            )
            db.session.add(program)
            db.session.commit()
            flash("Program added successfully", "success")
        
        elif action == "add_batch":
            program_id = request.form.get("program_id")
            name = request.form.get("batch_name")
            year = request.form.get("year")
            total_students = request.form.get("total_students")
            section_count = request.form.get("section_count")
            
            batch = Batch(
                program_id=int(program_id),
                name=name,
                year=int(year) if year else None,
                total_students=int(total_students) if total_students else None,
                section_count=int(section_count) if section_count else None
            )
            db.session.add(batch)
            db.session.commit()
            flash("Batch added successfully", "success")
        
        elif action == "add_section":
            batch_id = request.form.get("batch_id")
            name = request.form.get("section_name")
            student_count = request.form.get("student_count")
            coordinator = request.form.get("coordinator")
            
            section = Section(
                batch_id=int(batch_id),
                name=name,
                student_count=int(student_count) if student_count else None,
                coordinator=coordinator
            )
            db.session.add(section)
            db.session.commit()
            flash("Section added successfully", "success")
        
        return redirect(url_for("admin.programs"))
    
    programs = Program.query.join(Department).filter(Department.university_id == uni.id).all() if uni else []
    return render_template("admin/programs.html", programs=programs, departments=departments)


@admin_bp.route("/courses", methods=["GET", "POST"])
@login_required
def courses():
    require_admin()
    uni = University.query.first()
    programs = Program.query.join(Department).filter(Department.university_id == uni.id).all() if uni else []
    
    if request.method == "POST":
        action = request.form.get("action", "add")
        if action == "add":
            program_id = request.form.get("program_id")
            code = request.form.get("code")
            name = request.form.get("name")
            credit_hours = request.form.get("credit_hours")
            course_type = request.form.get("course_type")
            semester = request.form.get("semester")
            is_lab = request.form.get("is_lab") == "on"
            
            course = Course(
                program_id=int(program_id),
                code=code,
                name=name,
                credit_hours=int(credit_hours) if credit_hours else None,
                course_type=course_type,
                semester=int(semester) if semester else None,
                is_lab=is_lab
            )
            db.session.add(course)
            db.session.commit()
            flash("Course added successfully", "success")
            return redirect(url_for("admin.courses"))
    
    courses = Course.query.join(Program).join(Department).filter(Department.university_id == uni.id).all() if uni else []
    return render_template("admin/courses.html", courses=courses, programs=programs)


@admin_bp.route("/courses/<int:course_id>/delete", methods=["POST"])
@login_required
def delete_course(course_id):
    require_admin()
    course = Course.query.get_or_404(course_id)
    try:
        db.session.delete(course)
        db.session.commit()
        flash("Course deleted successfully", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Failed to delete course: {str(e)}", "danger")
    return redirect(url_for("admin.courses"))


@admin_bp.route("/courses/<int:course_id>/edit", methods=["POST"])
@login_required
def edit_course(course_id):
    require_admin()
    course = Course.query.get_or_404(course_id)
    try:
        program_id = request.form.get("program_id")
        code = request.form.get("code")
        name = request.form.get("name")
        credit_hours = request.form.get("credit_hours")
        course_type = request.form.get("course_type")
        semester = request.form.get("semester")
        is_lab = request.form.get("is_lab") == "on"

        if program_id:
            course.program_id = int(program_id)
        if code:
            course.code = code
        if name:
            course.name = name
        course.credit_hours = int(credit_hours) if credit_hours else None
        course.course_type = course_type or course.course_type
        course.semester = int(semester) if semester else None
        course.is_lab = is_lab

        db.session.commit()
        flash("Course updated successfully", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Failed to update course: {str(e)}", "danger")
    return redirect(url_for("admin.courses"))


@admin_bp.route("/departments/<int:department_id>/edit", methods=["POST"])
@login_required
def edit_department(department_id):
    require_admin()
    dept = Department.query.get_or_404(department_id)
    try:
        name = request.form.get("name")
        code = request.form.get("code")
        head = request.form.get("head_of_department")
        total = request.form.get("total_faculty_count")

        if name:
            dept.name = name
        if code:
            dept.code = code
        dept.head_of_department = head or None
        dept.total_faculty_count = int(total) if total else None

        db.session.commit()
        flash("Department updated successfully", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Failed to update department: {str(e)}", "danger")
    return redirect(url_for("admin.departments"))


@admin_bp.route("/buildings/<int:building_id>/edit", methods=["POST"])
@login_required
def edit_building(building_id):
    require_admin()
    building = Building.query.get_or_404(building_id)
    try:
        name = request.form.get("name")
        code = request.form.get("code")
        floors = request.form.get("floor_count")
        if name:
            building.name = name
        if code:
            building.code = code
        building.floor_count = int(floors) if floors else building.floor_count
        db.session.commit()
        flash("Building updated successfully", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Failed to update building: {str(e)}", "danger")
    return redirect(url_for("admin.buildings"))


@admin_bp.route("/teachers/<int:teacher_id>/edit", methods=["POST"])
@login_required
def edit_teacher(teacher_id):
    require_admin()
    teacher = Teacher.query.get_or_404(teacher_id)
    try:
        department_id = request.form.get("department_id")
        full_name = request.form.get("full_name")
        employee_id = request.form.get("employee_id")
        email = request.form.get("email")
        designation = request.form.get("designation")
        qualifications = request.form.get("qualifications")
        max_weekly_load = request.form.get("max_weekly_load")
        preferences_json = request.form.get("preferences_json")

        if department_id:
            teacher.department_id = int(department_id)
        if full_name:
            teacher.full_name = full_name
        if employee_id:
            teacher.employee_id = employee_id
        if email:
            teacher.email = email
        teacher.designation = designation or None
        teacher.qualifications = qualifications or None
        teacher.max_weekly_load = int(max_weekly_load) if max_weekly_load else None
        teacher.preferences_json = preferences_json or None

        db.session.commit()
        flash("Teacher updated successfully", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Failed to update teacher: {str(e)}", "danger")
    return redirect(url_for("admin.teachers"))


@admin_bp.route("/teachers", methods=["GET", "POST"])
@login_required
def teachers():
    require_admin()
    uni = University.query.first()
    departments = Department.query.filter_by(university_id=uni.id).all() if uni else []
    
    if request.method == "POST":
        department_id = request.form.get("department_id")
        full_name = request.form.get("full_name")
        employee_id = request.form.get("employee_id")
        email = request.form.get("email")
        designation = request.form.get("designation")
        qualifications = request.form.get("qualifications")
        max_weekly_load = request.form.get("max_weekly_load")
        preferences_json = request.form.get("preferences_json")
        
        teacher = Teacher(
            department_id=int(department_id),
            full_name=full_name,
            employee_id=employee_id,
            email=email,
            designation=designation,
            qualifications=qualifications,
            max_weekly_load=int(max_weekly_load) if max_weekly_load else None,
            preferences_json=preferences_json
        )
        db.session.add(teacher)
        db.session.commit()
        flash("Teacher added successfully", "success")
        return redirect(url_for("admin.teachers"))
    
    teachers = Teacher.query.join(Department).filter(Department.university_id == uni.id).all() if uni else []
    return render_template("admin/teachers.html", teachers=teachers, departments=departments)


@admin_bp.route("/teachers/<int:teacher_id>/delete", methods=["POST"])
@login_required
def delete_teacher(teacher_id):
    require_admin()
    teacher = Teacher.query.get_or_404(teacher_id)
    try:
        db.session.delete(teacher)
        db.session.commit()
        flash("Teacher deleted successfully", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Failed to delete teacher: {str(e)}", "danger")
    return redirect(url_for("admin.teachers"))


@admin_bp.route("/import", methods=["GET", "POST"])
@login_required
def import_data():
    require_admin()
    uni = University.query.first()
    departments = Department.query.filter_by(university_id=uni.id).all() if uni else []
    programs = Program.query.join(Department).filter(Department.university_id == uni.id).all() if uni else []
    buildings = Building.query.filter_by(university_id=uni.id).all() if uni else []
    
    if request.method == "POST":
        import_type = request.form.get("import_type")
        file = request.files.get("file")
        department_id = request.form.get("department_id")
        program_id = request.form.get("program_id")
        building_id = request.form.get("building_id")
        
        if not file:
            flash("Please select a file", "danger")
            return redirect(url_for("admin.import_data"))
        
        try:
            from services.import_service import import_courses_from_csv, import_teachers_from_csv, import_rooms_from_csv
            
            result = None
            if import_type == "courses":
                result = import_courses_from_csv(file, program_id=int(program_id) if program_id else None)
            elif import_type == "teachers":
                result = import_teachers_from_csv(file, department_id=int(department_id) if department_id else None)
            elif import_type == "rooms":
                result = import_rooms_from_csv(file, building_id=int(building_id) if building_id else None)
            else:
                flash("Invalid import type", "danger")
                return redirect(url_for("admin.import_data"))
            
            if result and result.get('success'):
                added = result.get('added', 0)
                errors = result.get('errors', [])
                if errors:
                    # Log first few errors to the server console for debugging
                    for e in errors[:5]:
                        print(f"[IMPORT ERROR] {e}")
                    detail_preview = " | ".join(errors[:3]) if errors else ""
                    flash(f"Imported {added} items. {len(errors)} errors occurred. {detail_preview}", "warning")
                else:
                    flash(f"Successfully imported {added} items", "success")
            else:
                flash(f"Import failed: {result.get('error', 'Unknown error')}", "danger")
        except Exception as e:
            flash(f"Import failed: {str(e)}", "danger")
        
        return redirect(url_for("admin.import_data"))
    
    return render_template("admin/import.html", departments=departments, programs=programs, buildings=buildings)
