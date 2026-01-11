from extensions import db


class Student(db.Model):
    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)
    registration_number = db.Column(db.String(50), unique=True, nullable=False)
    full_name = db.Column(db.String(255), nullable=False)
    program_id = db.Column(db.Integer, db.ForeignKey("programs.id"))
    batch_id = db.Column(db.Integer, db.ForeignKey("batches.id"))
    current_semester = db.Column(db.Integer)

    program = db.relationship("Program")
    batch = db.relationship("Batch")
    enrollments = db.relationship(
        "StudentEnrollment", back_populates="student", cascade="all, delete-orphan"
    )


class StudentEnrollment(db.Model):
    __tablename__ = "student_enrollments"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id"), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"), nullable=False)
    section_id = db.Column(db.Integer, db.ForeignKey("sections.id"), nullable=True)
    semester = db.Column(db.Integer, nullable=False)
    enrollment_type = db.Column(
        db.Enum("REGULAR", "REPEAT", "DROPPED_RETAKE", name="enrollment_type_enum"),
        nullable=False,
        default="REGULAR",
    )

    student = db.relationship("Student", back_populates="enrollments")
    course = db.relationship("Course")
    section = db.relationship("Section")
