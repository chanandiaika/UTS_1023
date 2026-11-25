from flask import Blueprint
from app.extensions import db
from app.models.alert import Alert
from app.utils.responses import success_response, error_response

alert_bp = Blueprint("alerts", __name__)

@alert_bp.get("/alerts")
def get_alerts():
    alerts = Alert.query.all()
    return success_response([a.to_dict() for a in alerts])

@alert_bp.put("/alerts/<int:alert_id>/resolve")
def resolve_alert(alert_id):
    alert = db.session.get(Alert, alert_id)
    if not alert:
        return error_response("Alert not found", 404)
    alert.status = "resolved"
    db.session.commit()
    return success_response(alert.to_dict(), "Alert resolved")