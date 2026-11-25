from app.extensions import db

class Location(db.Model):
    __tablename__ = "locations"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    building = db.Column(db.String(50))
    room = db.Column(db.String(50))
    description = db.Column(db.Text)