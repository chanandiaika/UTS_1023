from datetime import datetime, timezone
from app.extensions import db

class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="operator")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    incidents = db.relationship("Incident", backref="assigned_user", lazy=True)
    audit_logs = db.relationship("AuditLog", backref="user", lazy=True)

    def set_password(self, password):
        self.password_hash = f"hashed_{password}" # Simulasi hash untuk MVP