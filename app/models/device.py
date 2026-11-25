from datetime import datetime, timezone
from app.extensions import db


class Device(db.Model):
    __tablename__ = "devices"

    id = db.Column(db.Integer, primary_key=True)
    device_code = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(120), nullable=False)
    ip_address = db.Column(db.String(45))
    status = db.Column(db.String(20), default="active")
    risk_level = db.Column(db.String(20), default="low")
    last_seen_at = db.Column(db.DateTime)

    location_id = db.Column(
        db.Integer,
        db.ForeignKey("locations.id", ondelete="SET NULL")
    )
    device_type_id = db.Column(
        db.Integer,
        db.ForeignKey("device_types.id", ondelete="SET NULL")
    )

    location = db.relationship("Location", backref="devices")
    device_type = db.relationship("DeviceType", backref="devices")
    firmwares = db.relationship(
        "DeviceFirmware",
        backref="device",
        cascade="all, delete-orphan"
    )
    telemetry_records = db.relationship(
        "TelemetryRecord",
        backref="device",
        cascade="all, delete-orphan"
    )
    alerts = db.relationship(
        "Alert",
        backref="device",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "device_code": self.device_code,
            "name": self.name,
            "ip_address": self.ip_address,
            "status": self.status,
            "risk_level": self.risk_level,
            "last_seen_at": self.last_seen_at.isoformat() if self.last_seen_at else None,
            "location": self.location.name if self.location else None,
            "device_type": self.device_type.name if self.device_type else None,
        }