from flask import Flask
from app.extensions import db
from app.controllers.device_controller import device_bp
from app.controllers.telemetry_controller import telemetry_bp
from app.controllers.alert_controller import alert_bp
from app.controllers.incident_controller import incident_bp
from app.utils.responses import error_response


def create_app(config_object=None):
    app = Flask(__name__)

    app.config.from_mapping(
        SQLALCHEMY_DATABASE_URI="sqlite:///iot_sentinel.db",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        JSON_SORT_KEYS=False,
    )

    if config_object:
        app.config.update(config_object)

    db.init_app(app)

    # Daftarkan Blueprint MVC
    app.register_blueprint(device_bp, url_prefix="/api/v1")
    app.register_blueprint(telemetry_bp, url_prefix="/api/v1")
    app.register_blueprint(alert_bp, url_prefix="/api/v1")
    app.register_blueprint(incident_bp, url_prefix="/api/v1")

    @app.errorhandler(404)
    def not_found(error):
        return error_response("Resource not found", 404)

    @app.errorhandler(500)
    def internal_error(error):
        return error_response("Internal server error", 500)

    with app.app_context():
        # Impor semua model secara eksplisit agar terdaftar pada SQLAlchemy metadata secara berurutan
        from app.models.user import User
        from app.models.location import Location
        from app.models.device_type import DeviceType
        from app.models.device import Device
        from app.models.device_firmware import DeviceFirmware
        from app.models.telemetry import TelemetryRecord
        from app.models.alert import Alert
        from app.models.incident import Incident
        from app.models.audit_log import AuditLog
        
        db.create_all()

    return app