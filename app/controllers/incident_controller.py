from flask import Blueprint, request
from app.extensions import db
from app.models.incident import Incident
from app.models.alert import Alert
from app.utils.responses import success_response, error_response

incident_bp = Blueprint("incidents", __name__)

@incident_bp.get("/incidents")
def get_incidents():
    incidents = Incident.query.all()
    return success_response([i.to_dict() for i in incidents])

@incident_bp.post("/alerts/<int:alert_id>/incidents")
def create_incident_from_alert(alert_id):
    alert = db.session.get(Alert, alert_id)
    if not alert:
        return error_response("Alert not found", 404)
    
    payload = request.get_json(silent=True) or {}
    incident = Incident(
        alert_id=alert.id,
        title=payload.get("title", f"Incident for Alert #{alert.id}"),
        description=payload.get("description", alert.message),
        priority=payload.get("priority", "medium")
    )
    db.session.add(incident)
    db.session.commit()
    return success_response(incident.to_dict(), "Incident created", 201)