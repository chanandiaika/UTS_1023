from datetime import datetime, timezone
from app.extensions import db


class Alert(db.Model):
    __tablename__ = "alerts"

    id = db.Column(db.Integer, primary_key=True)
    device_id = db.Column(
        db.Integer,
        db.ForeignKey("devices.id", ondelete="CASCADE"),
        nullable=False
    )

    title = db.Column(db.String(150), nullable=False)
    message = db.Column(db.Text)
    severity = db.Column(db.String(20), default="medium")
    status = db.Column(db.String(20), default="open")
    detected_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    resolved_at = db.Column(db.DateTime)

    incidents = db.relationship("Incident", backref="alert", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "device_id": self.device_id,
            "title": self.title,
            "message": self.message,
            "severity": self.severity,
            "status": self.status,
            "detected_at": self.detected_at.isoformat() if self.detected_at else datetime.now(timezone.utc).isoformat(),
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
        }