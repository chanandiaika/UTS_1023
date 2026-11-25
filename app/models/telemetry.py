from datetime import datetime, timezone
from app.extensions import db


class TelemetryRecord(db.Model):
    __tablename__ = "telemetry_records"

    id = db.Column(db.Integer, primary_key=True)
    device_id = db.Column(
        db.Integer,
        db.ForeignKey("devices.id", ondelete="CASCADE"),
        nullable=False
    )

    temperature_c = db.Column(db.Float)
    cpu_usage = db.Column(db.Float)
    memory_usage = db.Column(db.Float)
    connection_status = db.Column(db.String(20), default="online")
    recorded_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    def to_dict(self):
        return {
            "id": self.id,
            "device_id": self.device_id,
            "temperature_c": self.temperature_c,
            "cpu_usage": self.cpu_usage,
            "memory_usage": self.memory_usage,
            "connection_status": self.connection_status,
            "recorded_at": self.recorded_at.isoformat(),
        }