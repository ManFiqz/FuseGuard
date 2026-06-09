import json
from datetime import datetime
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt, get_jwt_identity
from extensions import db, socketio
from models import Alert, CircuitBreaker, Room, User

alerts_bp = Blueprint("alerts", __name__)


def _technician_room_ids():
    """Return allowed room IDs for a technician, or None if unrestricted."""
    claims = get_jwt()
    if claims.get("role") != "technician":
        return None
    user = User.query.get(int(get_jwt_identity()))
    if not user:
        return None
    floors = json.loads(user.floor_assignments or "[]")
    if not floors:
        return None
    return [r.id for r in Room.query.filter(Room.floor.in_(floors)).with_entities(Room.id)]


@alerts_bp.route("/api/alerts")
@jwt_required()
def alerts():
    status_filter = request.args.get("status", "open")
    room_filter   = request.args.get("room", "").strip()

    query = Alert.query.order_by(Alert.created_at.desc())

    if status_filter != "all":
        query = query.filter_by(status=status_filter)

    if room_filter:
        query = query.filter(Alert.room_id == room_filter)

    allowed_ids = _technician_room_ids()
    if allowed_ids is not None:
        query = query.filter(Alert.room_id.in_(allowed_ids))

    return jsonify([a.to_dict() for a in query.all()])


@alerts_bp.route("/api/alerts/<int:alert_id>/acknowledge", methods=["PATCH"])
@jwt_required()
def acknowledge_alert(alert_id):
    alert = Alert.query.get_or_404(alert_id)
    if alert.status == "open":
        alert.status = "acknowledged"
        alert.acknowledged_at = datetime.utcnow()
        db.session.commit()
    return jsonify(alert.to_dict())


@alerts_bp.route("/api/alerts/<int:alert_id>/resolve", methods=["PATCH"])
@jwt_required()
def resolve_alert(alert_id):
    alert = Alert.query.get_or_404(alert_id)
    if alert.status in ("open", "acknowledged"):
        alert.status = "resolved"
        alert.resolved_at = datetime.utcnow()

        # Also reset the circuit breaker so the dashboard icon clears
        breaker = CircuitBreaker.query.filter_by(
            room_id=alert.room_id, label=alert.breaker_label
        ).first()
        if breaker and breaker.status == "TRIPPED":
            breaker.status = "ON"
            breaker.last_changed_at = datetime.utcnow()

        db.session.commit()

        # Push live update to dashboard
        room = Room.query.get(alert.room_id)
        if room:
            socketio.emit("breaker_update", room.to_dict())

    return jsonify(alert.to_dict())
