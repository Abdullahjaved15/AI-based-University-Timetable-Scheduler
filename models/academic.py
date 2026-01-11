from extensions import db


class Department(db.Model):
    __tablename__ = "departments"

    id = db.Column(db.Integer, primary_key=True)
    university_id = db.Column(
        db.Integer, db.ForeignKey("universities.id"), nullable=False
    )
    name = db.Column(db.String(255), nullable=False)
    code = db.Column(db.String(20), nullable=False, unique=True)
    head_of_department = db.Column(db.String(255))
    total_faculty_count = db.Column(db.Integer)

    university = db.relationship("University", back_populates="departments")
    programs = db.relationship(
        "Program", back_populates="department", cascade="all, delete-orphan"
    )
    teachers = db.relationship(
        "Teacher", back_populates="department", cascade="all, delete-orphan"
    )


class Program(db.Model):
    __tablename__ = "programs"

    id = db.Column(db.Integer, primary_key=True)
    department_id = db.Column(
        db.Integer, db.ForeignKey("departments.id"), nullable=False
    )
    name = db.Column(db.String(255), nullable=False)
    code = db.Column(db.String(20), nullable=False, unique=True)
    duration_years = db.Column(db.Integer)
    total_credits = db.Column(db.Integer)

    department = db.relationship("Department", back_populates="programs")
    batches = db.relationship(
        "Batch", back_populates="program", cascade="all, delete-orphan"
    )
    courses = db.relationship(
        "Course", back_populates="program", cascade="all, delete-orphan"
    )


class Batch(db.Model):
    __tablename__ = "batches"

    id = db.Column(db.Integer, primary_key=True)
    program_id = db.Column(db.Integer, db.ForeignKey("programs.id"), nullable=False)
    name = db.Column(db.String(50), nullable=False)  # FA25, SP25
    year = db.Column(db.Integer)
    total_students = db.Column(db.Integer)
    section_count = db.Column(db.Integer)

    program = db.relationship("Program", back_populates="batches")
    sections = db.relationship(
        "Section", back_populates="batch", cascade="all, delete-orphan"
    )


class Section(db.Model):
    __tablename__ = "sections"

    id = db.Column(db.Integer, primary_key=True)
    batch_id = db.Column(db.Integer, db.ForeignKey("batches.id"), nullable=False)
    name = db.Column(db.String(10), nullable=False)  # A, B, C
    student_count = db.Column(db.Integer)
    coordinator = db.Column(db.String(255))

    batch = db.relationship("Batch", back_populates="sections")
    timetable_entries = db.relationship(
        "TimetableEntry", back_populates="section", cascade="all, delete-orphan"
    )


class Course(db.Model):
    __tablename__ = "courses"

    id = db.Column(db.Integer, primary_key=True)
    program_id = db.Column(db.Integer, db.ForeignKey("programs.id"), nullable=False)
    code = db.Column(db.String(50), nullable=False)
    name = db.Column(db.String(255), nullable=False)
    credit_hours = db.Column(db.Integer)
    course_type = db.Column(
        db.Enum("THEORY", "LAB", name="course_type_enum"), nullable=False
    )
    semester = db.Column(db.Integer)
    is_lab = db.Column(db.Boolean, default=False)

    program = db.relationship("Program", back_populates="courses")
    # For prerequisites, you can later add a self-referential many-to-many table.


class Teacher(db.Model):
    __tablename__ = "teachers"

    id = db.Column(db.Integer, primary_key=True)
    department_id = db.Column(
        db.Integer, db.ForeignKey("departments.id"), nullable=False
    )
    full_name = db.Column(db.String(255), nullable=False)
    employee_id = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    designation = db.Column(db.String(100))
    qualifications = db.Column(db.String(255))
    max_weekly_load = db.Column(db.Integer)
    preferences_json = db.Column(db.Text)  # store time/room preferences as JSON

    department = db.relationship("Department", back_populates="teachers")
    timetable_entries = db.relationship(
        "TimetableEntry", back_populates="teacher", cascade="all, delete-orphan"
    )
