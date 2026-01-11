from extensions import db


class University(db.Model):
    __tablename__ = "universities"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    total_student_capacity = db.Column(db.Integer)
    academic_year_start = db.Column(db.Date)
    academic_year_end = db.Column(db.Date)
    working_days = db.Column(db.String(50))  # e.g. "Mon-Fri"
    break_start = db.Column(db.Time)
    break_end = db.Column(db.Time)

    departments = db.relationship(
        "Department", back_populates="university", cascade="all, delete-orphan"
    )
    buildings = db.relationship(
        "Building", back_populates="university", cascade="all, delete-orphan"
    )


class Building(db.Model):
    __tablename__ = "buildings"

    id = db.Column(db.Integer, primary_key=True)
    university_id = db.Column(
        db.Integer, db.ForeignKey("universities.id"), nullable=False
    )
    name = db.Column(db.String(255), nullable=False)
    code = db.Column(db.String(20), nullable=False)
    floor_count = db.Column(db.Integer)

    university = db.relationship("University", back_populates="buildings")
    rooms = db.relationship(
        "Room", back_populates="building", cascade="all, delete-orphan"
    )


class Room(db.Model):
    __tablename__ = "rooms"

    id = db.Column(db.Integer, primary_key=True)
    building_id = db.Column(db.Integer, db.ForeignKey("buildings.id"), nullable=False)
    room_number = db.Column(db.String(50), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    room_type = db.Column(
        db.Enum("THEORY", "LAB", name="room_type_enum"), nullable=False
    )
    equipment = db.Column(db.String(255))
    special_features = db.Column(db.String(255))

    building = db.relationship("Building", back_populates="rooms")
    timetable_entries = db.relationship(
        "TimetableEntry", back_populates="room", cascade="all, delete-orphan"
    )
