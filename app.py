from flask import Flask

from config import Config
from extensions import db, migrate, login_manager


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # Import models so that Alembic sees them
    from models import university, academic, schedule, user  # noqa: F401
    from models.user import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register blueprints
    from routes.auth import auth_bp
    from routes.admin import admin_bp
    from routes.schedule import schedule_bp
    from routes.api import api_bp
    from routes.export import export_bp
    from routes.reports import reports_bp

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(schedule_bp, url_prefix="/schedule")
    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(export_bp, url_prefix="/export")
    app.register_blueprint(reports_bp, url_prefix="/reports")

    @app.route("/")
    def index():
        from flask_login import current_user
        from flask import render_template, redirect, url_for
        from models.academic import Section, Course, Teacher
        from models.university import Room
        from models.schedule import TimetableEntry

        if not current_user.is_authenticated:
            return redirect(url_for("auth.login"))

        # Admins see the full dashboard; viewers see a simplified dashboard
        if getattr(current_user, "role", None) == "ADMIN":
            entries = (
                TimetableEntry.query.order_by(TimetableEntry.day_of_week, TimetableEntry.start_time).all()
            )
            timetable_payload = [
                {
                    "section_id": e.section_id,
                    "course_id": e.course_id,
                    "teacher_id": e.teacher_id,
                    "room_id": e.room_id,
                    "day_of_week": e.day_of_week,
                    "start_time": e.start_time.strftime("%H:%M:%S"),
                    "end_time": e.end_time.strftime("%H:%M:%S"),
                    "is_lab": bool(getattr(e, "is_lab", False)),
                }
                for e in entries
            ]
            try:
                from ai_engine.conflict_detector import detect_conflicts
                conflict_count = len(detect_conflicts(timetable_payload))
            except Exception:
                conflict_count = 0
            stats = {
                "total_sections": Section.query.count(),
                "total_teachers": Teacher.query.count(),
                "total_rooms": Room.query.count(),
                "total_courses": Course.query.count(),
                "scheduled_classes": len(entries),
                "conflict_count": conflict_count,
            }
            return render_template("dashboard.html", stats=stats)
        return render_template("viewer_dashboard.html")

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(debug=True)
