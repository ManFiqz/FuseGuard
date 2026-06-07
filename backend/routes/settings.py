from datetime import datetime
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from extensions import db
from models import Setting, Alert, CircuitBreaker
from utils import require_role

settings_bp = Blueprint("settings", __name__)

# Keys that are allowed to be read/written through the API
ALLOWED_KEYS = {
    "hotel_name",
    "trip_alert_severity",
    "auto_resolve_on_reset",
    "alert_repeat_minutes",
    "heartbeat_timeout_seconds",
    "offline_alert_enabled",
}


@settings_bp.route("/api/settings", methods=["GET"])
@jwt_required()
def get_settings():
    rows = Setting.query.filter(Setting.key.in_(ALLOWED_KEYS)).all()
    result = {r.key: r.value for r in rows}
    return jsonify(result)


@settings_bp.route("/api/settings", methods=["PATCH"])
@jwt_required()
@require_role("manager")
def update_settings():
    data = request.get_json(force=True) or {}
    for key, value in data.items():
        if key not in ALLOWED_KEYS:
            continue
        row = Setting.query.get(key)
        if row:
            row.value = str(value)
            row.updated_at = datetime.utcnow()
        else:
            db.session.add(Setting(key=key, value=str(value)))
    db.session.commit()
    rows = Setting.query.filter(Setting.key.in_(ALLOWED_KEYS)).all()
    return jsonify({r.key: r.value for r in rows})


@settings_bp.route("/api/settings/system-info", methods=["GET"])
@jwt_required()
def system_info():
    """Read-only counts used by the Settings page info panel."""
    from models import Room
    total_rooms    = Room.query.count()
    total_breakers = CircuitBreaker.query.count()
    tripped        = CircuitBreaker.query.filter_by(status="TRIPPED").count()
    open_alerts    = Alert.query.filter_by(status="open").count()
    return jsonify({
        "total_rooms":    total_rooms,
        "total_breakers": total_breakers,
        "tripped_now":    tripped,
        "open_alerts":    open_alerts,
    })


@settings_bp.route("/api/settings/resolve-all", methods=["POST"])
@jwt_required()
@require_role("manager")
def resolve_all():
    """Bulk-resolve every open/acknowledged alert (manager danger zone)."""
    now = datetime.utcnow()
    updated = (
        Alert.query
        .filter(Alert.status.in_(["open", "acknowledged"]))
        .all()
    )
    for a in updated:
        a.status = "resolved"
        a.resolved_at = now
    db.session.commit()
    return jsonify({"resolved": len(updated)})
