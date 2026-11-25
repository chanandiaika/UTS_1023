from flask import jsonify


def success_response(data=None, message="Success", status=200, meta=None):
    payload = {
        "success": True,
        "message": message,
        "data": data,
    }

    if meta:
        payload["meta"] = meta

    return jsonify(payload), status


def error_response(message, status=400, details=None):
    payload = {
        "success": False,
        "error": {
            "message": message,
            "status": status,
            "details": details or {},
        },
    }

    return jsonify(payload), status