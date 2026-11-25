from app.extensions import db

class DeviceFirmware(db.Model):
    __tablename__ = "device_firmwares"
    id = db.Column(db.Integer, primary_key=True)
    device_id = db.Column(db.Integer, db.ForeignKey("devices.id", ondelete="CASCADE"), nullable=False)
    version = db.Column(db.String(50), nullable=False)
    is_current = db.Column(db.Boolean, default=True)
    vulnerability_note = db.Column(db.Text)