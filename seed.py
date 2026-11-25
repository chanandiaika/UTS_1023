from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.location import Location
from app.models.device_type import DeviceType
from app.models.device import Device
from app.models.device_firmware import DeviceFirmware
from app.models.telemetry import TelemetryRecord
from app.models.alert import Alert
from app.models.incident import Incident
from app.models.audit_log import AuditLog

app = create_app()

with app.app_context():
    db.drop_all()
    db.create_all()

    admin = User(
        username="admin",
        email="admin@example.com",
        role="admin",
    )
    admin.set_password("Admin123!")

    office = Location(name="Main Office", building="A", room="101")
    camera_type = DeviceType(name="IP Camera", category="surveillance")
    sensor_type = DeviceType(name="Environmental Sensor", category="IoT sensor")

    db.session.add_all([admin, office, camera_type, sensor_type])
    db.session.commit()

    camera = Device(
        device_code="IOT-CAM-001",
        name="CCTV Lobby",
        ip_address="192.168.1.50",
        risk_level="medium",
        location_id=office.id,
        device_type_id=camera_type.id,
    )

    sensor = Device(
        device_code="IOT-ENV-001",
        name="Temperature Sensor",
        ip_address="192.168.1.61",
        risk_level="low",
        location_id=office.id,
        device_type_id=sensor_type.id,
    )

    db.session.add_all([camera, sensor])
    db.session.commit()

    db.session.add_all([
        DeviceFirmware(
            device_id=camera.id,
            version="2.1.4",
            vulnerability_note="Simulated outdated firmware",
        ),
        TelemetryRecord(
            device_id=sensor.id,
            temperature_c=75,
            cpu_usage=96,
            memory_usage=93,
        ),
        Alert(
            device_id=sensor.id,
            title="High temperature detected",
            message="Temperature exceeded safe threshold",
            severity="critical",
        ),
    ])

    db.session.commit()
    print("Seed data created successfully.")