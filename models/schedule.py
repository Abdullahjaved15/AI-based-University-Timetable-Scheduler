from extensions import db


class TimetableEntry(db.Model):
    __tablename__ = "timetable_entries"

    id = db.Column(db.Integer, primary_key=True)
    section_id = db.Column(db.Integer, db.ForeignKey("sections.id"), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey("teachers.id"), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey("rooms.id"), nullable=False)

    day_of_week = db.Column(
        db.Enum("MON", "TUE", "WED", "THU", "FRI", "SAT", name="dow_enum"),
        nullable=False,
    )
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    is_lab = db.Column(db.Boolean, default=False)

    section = db.relationship("Section", back_populates="timetable_entries")
    course = db.relationship("Course")
    teacher = db.relationship("Teacher", back_populates="timetable_entries")
    room = db.relationship("Room", back_populates="timetable_entries")


class ExamSchedule(db.Model):
    __tablename__ = "exam_schedules"

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey("rooms.id"), nullable=False)
    date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    exam_type = db.Column(
        db.Enum("MID", "FINAL", "QUIZ", "LAB", name="exam_type_enum"),
        nullable=False,
    )
    invigilator_id = db.Column(
        db.Integer, db.ForeignKey("teachers.id"), nullable=True
    )

    course = db.relationship("Course")
    room = db.relationship("Room")
    invigilator = db.relationship("Teacher")
