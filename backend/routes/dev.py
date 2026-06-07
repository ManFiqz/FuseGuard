"""
Development-only endpoints — registered only when FLASK_ENV=development.
Used to simulate Raspberry Pi events without a real MQTT broker or hardware.
"""

from flask import Blueprint, jsonify, request, current_app
from services.alert_engine import process_breaker_update

dev_bp = Blueprint("dev", __name__)


@dev_bp.route("/api/dev/simulate", methods=["POST"])
def simulate():
    """
    Simulate a reed switch state change.
    Body: {"room_id": "102", "breaker": "B1", "status": "TRIPPED"}
    """
    data = request.get_json(silent=True) or {}
    room_id = data.get("room_id", "102")
    breaker = data.get("breaker", "B1")
    status = data.get("status", "TRIPPED")

    if status not in ("ON", "TRIPPED"):
        return jsonify({"error": "status must be ON or TRIPPED"}), 400

    process_breaker_update(
        current_app._get_current_object(),
        room_id,
        {breaker: status},
    )
    return jsonify({"ok": True, "room": room_id, "breaker": breaker, "status": status})
