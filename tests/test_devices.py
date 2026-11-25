import pytest
from app import create_app
from app.extensions import db
from app.models.location import Location
from app.models.device_type import DeviceType


@pytest.fixture
def client():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
    })
    with app.app_context():
        db.create_all()
        loc = Location(name="Office")
        dtype = DeviceType(name="Sensor")
        db.session.add_all([loc, dtype])
        db.session.commit()
        yield app.test_client()


def test_create_device_success(client):
    res = client.post("/api/v1/devices", json={
        "device_code": "IOT-DEV-001",
        "name": "Test Sensor",
        "ip_address": "192.168.1.10",
        "location_id": 1,
        "device_type_id": 1
    })
    assert res.status_code == 201
    assert res.get_json()["data"]["device_code"] == "IOT-DEV-001"


def test_create_device_validation_error(client):
    response = client.post("/api/v1/devices", json={
        "device_code": "a",
        "name": "",
        "ip_address": "999.999.999.999",
    })

    assert response.status_code == 422
    body = response.get_json()

    assert body["success"] is False
    assert "device_code" in body["error"]["details"]
    assert "ip_address" in body["error"]["details"]


def test_ingest_telemetry_creates_alert(client):
    client.post("/api/v1/devices", json={
        "device_code": "IOT-SENSOR-01",
        "name": "Temperature Sensor",
    })

    response = client.post("/api/v1/devices/1/telemetry", json={
        "temperature_c": 85,
        "cpu_usage": 98,
        "memory_usage": 95,
    })

    assert response.status_code == 201
    assert len(response.get_json()["data"]["alerts"]) == 2


def test_ingest_telemetry_invalid_value(client):
    # Buat perangkat terlebih dahulu agar ID 1 tersedia
    client.post("/api/v1/devices", json={
        "device_code": "IOT-SENSOR-02",
        "name": "Humidity Sensor",
    })

    response = client.post("/api/v1/devices/1/telemetry", json={
        "temperature_c": 30,
        "cpu_usage": 150,
        "memory_usage": 50,
    })

    assert response.status_code == 422