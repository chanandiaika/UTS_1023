from flask import Blueprint, request
from app.extensions import db
from app.models.device import Device
from app.models.location import Location
from app.models.device_type import DeviceType
from app.models.audit_log import AuditLog
from app.utils.responses import success_response, error_response
from app.schemas.validators import validate_device_payload

device_bp = Blueprint("devices", __name__)


@device_bp.get("/devices")
def get_devices():
    search = request.args.get("search", "").strip()
    status = request.args.get("status")
    risk_level = request.args.get("risk_level")
    sort_by = request.args.get("sort_by", "id")
    order = request.args.get("order", "asc")
    page = max(request.args.get("page", 1, type=int), 1)
    per_page = min(max(request.args.get("per_page", 10, type=int), 1), 100)

    query = Device.query

    if search:
        query = query.filter(
            Device.name.ilike(f"%{search}%")
            | Device.device_code.ilike(f"%{search}%")
        )

    if status:
        query = query.filter(Device.status == status)

    if risk_level:
        query = query.filter(Device.risk_level == risk_level)

    allowed_sort = {
        "id": Device.id,
        "name": Device.name,
        "risk_level": Device.risk_level,
        "last_seen_at": Device.last_seen_at,
    }

    sort_column = allowed_sort.get(sort_by, Device.id)

    if order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    meta = {
        "page": pagination.page,
        "per_page": pagination.per_page,
        "total_items": pagination.total,
        "total_pages": pagination.pages,
    }

    return success_response(
        [device.to_dict() for device in pagination.items],
        meta=meta
    )


@device_bp.post("/devices")
def create_device():
    payload = request.get_json(silent=True) or {}
    errors = validate_device_payload(payload)

    if errors:
        return error_response("Validation failed", 422, errors)

    if Device.query.filter_by(device_code=payload["device_code"]).first():
        return error_response("Device code already exists", 409)

    location = db.session.get(Location, payload.get("location_id"))
    device_type = db.session.get(DeviceType, payload.get("device_type_id"))

    if payload.get("location_id") and not location:
        return error_response("Location not found", 404)

    if payload.get("device_type_id") and not device_type:
        return error_response("Device type not found", 404)

    device = Device(
        device_code=payload["device_code"],
        name=payload["name"],
        ip_address=payload.get("ip_address"),
        status=payload.get("status", "active"),
        risk_level=payload.get("risk_level", "low"),
        location_id=payload.get("location_id"),
        device_type_id=payload.get("device_type_id"),
    )

    db.session.add(device)
    db.session.commit()

    AuditLog.log(
        action="CREATE",
        entity="device",
        entity_id=device.id,
        detail=f"Created device {device.device_code}"
    )

    return success_response(device.to_dict(), "Device created", 201)


@device_bp.get("/devices/<int:device_id>")
def get_device(device_id):
    device = db.session.get(Device, device_id)

    if not device:
        return error_response("Device not found", 404)

    return success_response(device.to_dict())


@device_bp.put("/devices/<int:device_id>")
def update_device(device_id):
    device = db.session.get(Device, device_id)

    if not device:
        return error_response("Device not found", 404)

    payload = request.get_json(silent=True) or {}

    if "name" in payload and not payload["name"].strip():
        return error_response("Validation failed", 422, {"name": "Name is required"})

    if "device_code" in payload:
        existing = Device.query.filter(
            Device.device_code == payload["device_code"],
            Device.id != device_id
        ).first()

        if existing:
            return error_response("Device code already exists", 409)

        device.device_code = payload["device_code"]

    for field in ["name", "ip_address", "status", "risk_level"]:
        if field in payload:
            setattr(device, field, payload[field])

    db.session.commit()

    AuditLog.log(
        action="UPDATE",
        entity="device",
        entity_id=device.id,
        detail=f"Updated device {device.device_code}"
    )

    return success_response(device.to_dict(), "Device updated")


@device_bp.delete("/devices/<int:device_id>")
def delete_device(device_id):
    device = db.session.get(Device, device_id)

    if not device:
        return error_response("Device not found", 404)

    device_code = device.device_code
    db.session.delete(device)
    db.session.commit()

    AuditLog.log(
        action="DELETE",
        entity="device",
        entity_id=device_id,
        detail=f"Deleted device {device_code}"
    )

    return success_response(message="Device deleted", status=200)