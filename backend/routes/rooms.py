from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from extensions import db
from models import Room, CircuitBreaker, Alert

rooms_bp = Blueprint("rooms", __name__)


@rooms_bp.route("/api/summary")
@jwt_required()
def summary():
    total_rooms = Room.query.count()
    total_tripped_breakers = CircuitBreaker.query.filter_by(status="TRIPPED").count()

    # A room is "Tripped" if at least one of its breakers is TRIPPED
    tripped_room_count = (
        db.session.query(CircuitBreaker.room_id)
        .filter(CircuitBreaker.status == "TRIPPED")
        .distinct()
        .count()
    )
    active_alerts = Alert.query.filter_by(status="open").count()

    return jsonify({
        "totalRooms": total_rooms,
        "activeAlerts": active_alerts,
        "normalStatus": total_rooms - tripped_room_count,
        "trippedBreakers": total_tripped_breakers,
    })


@rooms_bp.route("/api/rooms")
@jwt_required()
def rooms():
    all_rooms = (
        Room.query
        .order_by(Room.floor.asc(), Room.id.asc())
        .all()
    )
    return jsonify([r.to_dict() for r in all_rooms])


@rooms_bp.route("/api/rooms/<room_id>")
@jwt_required()
def room_detail(room_id):
    room = Room.query.get_or_404(room_id)
    return jsonify(room.to_dict())
