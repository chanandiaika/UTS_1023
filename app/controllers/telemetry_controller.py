from flask import Blueprint, request
from app.extensions import db
from app.models.device import Device
from app.models.telemetry import TelemetryRecord
from app.models.alert import Alert
from app.utils.responses import success_response, error_response

telemetry_bp = Blueprint("telemetry", __name__)


@telemetry_bp.post("/devices/<int:device_id>/telemetry")
def ingest_telemetry(device_id):
    device = db.session.get(Device, device_id)

    if not device:
        return error_response("Device not found", 404)

    payload = request.get_json(silent=True) or {}

    try:
        temperature = float(payload["temperature_c"])
        cpu_usage = float(payload["cpu_usage"])
        memory_usage = float(payload["memory_usage"])
    except (KeyError, TypeError, ValueError):
        return error_response(
            "Validation failed",
            422,
            {
                "temperature_c": "Numeric value is required",
                "cpu_usage": "Numeric value is required",
                "memory_usage": "Numeric value is required",
            },
        )

    if not 0 <= cpu_usage <= 100 or not 0 <= memory_usage <= 100:
        return error_response(
            "Validation failed",
            422,
            {"usage": "CPU and memory usage must be between 0 and 100"},
        )

    telemetry = TelemetryRecord(
        device_id=device.id,
        temperature_c=temperature,
        cpu_usage=cpu_usage,
        memory_usage=memory_usage,
        connection_status=payload.get("connection_status", "online"),
    )

    device.last_seen_at = telemetry.recorded_at
    db.session.add(telemetry)

    alerts_created = []

    if cpu_usage >= 90 or memory_usage >= 90:
        alert = Alert(
            device_id=device.id,
            title="Resource usage anomaly",
            message=f"CPU {cpu_usage}% or memory {memory_usage}% exceeded threshold",
            severity="high",
        )
        db.session.add(alert)
        alerts_created.append(alert.to_dict())

    if temperature >= 70:
        alert = Alert(
            device_id=device.id,
            title="High temperature detected",
            message=f"Device temperature reached {temperature}C",
            severity="critical",
        )
        db.session.add(alert)
        alerts_created.append(alert.to_dict())

    db.session.commit()

    return success_response(
        {
            "telemetry": telemetry.to_dict(),
            "alerts": alerts_created,
        },
        "Telemetry ingested",
        201,
    )


@telemetry_bp.get("/devices/<int:device_id>/telemetry")
def get_telemetry(device_id):
    device = db.session.get(Device, device_id)

    if not device:
        return error_response("Device not found", 404)

    page = max(request.args.get("page", 1, type=int), 1)
    per_page = min(max(request.args.get("per_page", 10, type=int), 1), 100)
    status = request.args.get("connection_status")

    query = TelemetryRecord.query.filter_by(device_id=device_id)

    if status:
        query = query.filter_by(connection_status=status)

    pagination = query.order_by(
        TelemetryRecord.recorded_at.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)

    meta = {
        "page": pagination.page,
        "per_page": pagination.per_page,
        "total_items": pagination.total,
        "total_pages": pagination.pages,
    }

    return success_response(
        [item.to_dict() for item in pagination.items],
        meta=meta
    )