from datetime import datetime, timezone
from app.extensions import db

class Incident(db.Model):
    __tablename__ = "incidents"
    id = db.Column(db.Integer, primary_key=True)
    alert_id = db.Column(db.Integer, db.ForeignKey("alerts.id", ondelete="CASCADE"), nullable=False)
    assigned_to = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"))
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default="open")
    priority = db.Column(db.String(20), default="medium")
    opened_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    closed_at = db.Column(db.DateTime)

    def to_dict(self):
        return {
            "id": self.id,
            "alert_id": self.alert_id,
            "assigned_to": self.assigned_to,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "priority": self.priority,
            "opened_at": self.opened_at.isoformat(),
        }