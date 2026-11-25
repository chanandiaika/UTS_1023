from app.extensions import db

class DeviceType(db.Model):
    __tablename__ = "device_types"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50))
    description = db.Column(db.Text)