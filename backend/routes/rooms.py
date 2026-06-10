import json
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt, get_jwt_identity
from extensions import db
from models import Room, CircuitBreaker, Alert, User

rooms_bp = Blueprint("rooms", __name__)


def _technician_floors():
    """
    If the current user is a technician with assigned floors, return that list.
    Otherwise return None (= no restriction).
    """
    claims = get_jwt()
    if claims.get("role") != "technician":
        return None
    user = User.query.get(int(get_jwt_identity()))
    if not user:
        return None
    floors = json.loads(user.floor_assignments or "[]")
    return floors if floors else None  # empty assignment = see everything


@rooms_bp.route("/api/summary")
@jwt_required()
def summary():
    floors = _technician_floors()

    room_q = Room.query
    breaker_q = CircuitBreaker.query
    alert_q = Alert.query.filter_by(status="open")

    if floors:
        room_q    = room_q.filter(Room.floor.in_(floors))
        room_ids  = [r.id for r in room_q.with_entities(Room.id)]
        breaker_q = breaker_q.filter(CircuitBreaker.room_id.in_(room_ids))
        alert_q   = alert_q.filter(Alert.room_id.in_(room_ids))

    total_rooms      = room_q.count()
    tripped_breakers = breaker_q.filter_by(status="TRIPPED").count()
    tripped_rooms    = (
        db.session.query(CircuitBreaker.room_id)
        .filter(CircuitBreaker.status == "TRIPPED")
        .filter(CircuitBreaker.room_id.in_([r.id for r in room_q.with_entities(Room.id)]))
        .distinct()
        .count()
    ) if floors else (
        db.session.query(CircuitBreaker.room_id)
        .filter(CircuitBreaker.status == "TRIPPED")
        .distinct()
        .count()
    )
    active_alerts = alert_q.count()

    return jsonify({
        "totalRooms":      total_rooms,
        "activeAlerts":    active_alerts,
        "normalStatus":    total_rooms - tripped_rooms,
        "trippedBreakers": tripped_breakers,
    })


@rooms_bp.route("/api/rooms")
@jwt_required()
def rooms():
    floors = _technician_floors()
    query = Room.query.order_by(Room.floor.asc(), Room.id.asc())
    if floors:
        query = query.filter(Room.floor.in_(floors))
    return jsonify([r.to_dict() for r in query.all()])


@rooms_bp.route("/api/rooms/<room_id>")
@jwt_required()
def room_detail(room_id):
    room = Room.query.get_or_404(room_id)
    floors = _technician_floors()
    if floors and room.floor not in floors:
        return jsonify({"error": "Access denied"}), 403
    return jsonify(room.to_dict())


@rooms_bp.route("/api/rooms/<room_id>", methods=["PATCH"])
@jwt_required()
def update_room(room_id):
    if get_jwt().get("role") != "manager":
        return jsonify({"error": "Manager access required"}), 403

    room = Room.query.get_or_404(room_id)
    data = request.get_json(silent=True) or {}

    if "name" in data:
        room.name = data["name"].strip() or None
    if "floor" in data:
        try:
            room.floor = int(data["floor"])
        except (ValueError, TypeError):
            return jsonify({"error": "Floor must be a number"}), 400

    for label, name in (data.get("circuits") or {}).items():
        cb = CircuitBreaker.query.filter_by(room_id=room_id, label=label).first()
        if cb:
            cb.name = name.strip() or None

    db.session.commit()
    return jsonify(room.to_dict())
