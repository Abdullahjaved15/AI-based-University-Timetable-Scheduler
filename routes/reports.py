from flask import Blueprint, render_template
from flask_login import login_required

from models.academic import Section, Teacher, Course
from models.university import Room
from models.schedule import TimetableEntry
from utils.auth import require_admin


reports_bp = Blueprint("reports", __name__, template_folder="../templates/reports")


@reports_bp.route("/analytics")
@login_required
def analytics():
    require_admin()
    # Calculate statistics
    stats = {
        'total_sections': Section.query.count(),
        'total_teachers': Teacher.query.count(),
        'total_rooms': Room.query.count(),
        'total_courses': Course.query.count(),
        'scheduled_classes': TimetableEntry.query.count(),
    }
    
    # Room utilization
    rooms = Room.query.all()
    room_utilization = []
    for room in rooms:
        entries = TimetableEntry.query.filter_by(room_id=room.id).count()
        utilization = (entries / 25) * 100 if entries > 0 else 0  # Assuming 25 slots per week max
        room_utilization.append({
            'name': f"{room.building.code}-{room.room_number}",
            'utilization': min(utilization, 100)
        })
    
    return render_template("reports/analytics.html", stats=stats, room_utilization=room_utilization)


@reports_bp.route("/")
@login_required
def index():
    require_admin()
    return render_template("reports/index.html")

