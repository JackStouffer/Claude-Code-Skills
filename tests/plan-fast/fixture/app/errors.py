from flask import jsonify


def api_error(status, code, message):
    """Every JSON error response in this API goes through here."""
    resp = jsonify({"error": {"code": code, "message": message}})
    resp.status_code = status
    return resp
