from extensions import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash


class User(db.Model, UserMixin):
    __tablename__ = "users"

    ROLE_ADMIN = "ADMIN"
    ROLE_VIEWER = "VIEWER"
    ROLE_CHOICES = (ROLE_ADMIN, ROLE_VIEWER)

    __table_args__ = (
        db.CheckConstraint("role IN ('ADMIN','VIEWER')", name="ck_users_role"),
    )

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default=ROLE_VIEWER)
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id"))
    teacher_id = db.Column(db.Integer, db.ForeignKey("teachers.id"))
    is_active = db.Column(db.Boolean, default=True)

    audit_logs = db.relationship("AuditLog", back_populates="user")

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def is_admin(self) -> bool:
        return self.role == self.ROLE_ADMIN

    def is_viewer(self) -> bool:
        return self.role == self.ROLE_VIEWER


class AuditLog(db.Model):
    __tablename__ = "audit_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    action = db.Column(db.String(255), nullable=False)
    entity_type = db.Column(db.String(100))
    entity_id = db.Column(db.Integer)
    timestamp = db.Column(db.DateTime, server_default=db.func.now())
    details = db.Column(db.Text)

    user = db.relationship("User", back_populates="audit_logs")
