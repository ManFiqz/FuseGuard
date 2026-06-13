"""
Core logic that runs whenever a reed switch state change arrives (via MQTT or simulator).
Mutates the DB and pushes Socket.IO events to all connected dashboard clients.
"""

import logging
from datetime import datetime
from extensions import db, socketio
from models import CircuitBreaker, Alert, Room, Setting

logger = logging.getLogger(__name__)


def _auto_discover(room_id, breaker_states):
    """Create room and/or circuits the first time an ESP32 publishes for them."""
    room = Room.query.get(room_id)
    if not room:
        try:
            floor = int(room_id) // 100
        except (ValueError, TypeError):
            floor = 0
        room = Room(id=room_id, floor=floor)
        db.session.add(room)
        db.session.flush()
        socketio.emit("new_room", room.to_dict())
        logger.info("Auto-discovered new room %s (floor %s)", room_id, floor)

    for label in breaker_states:
        if not label.startswith("B"):
            continue
        exists = CircuitBreaker.query.filter_by(room_id=room_id, label=label).first()
        if not exists:
            db.session.add(CircuitBreaker(room_id=room_id, label=label, status="ON"))
            logger.info("Auto-discovered circuit %s in room %s", label, room_id)

    db.session.flush()
    return Room.query.get(room_id)


def process_breaker_update(app, room_id, breaker_states: dict):
    """
    breaker_states: {"B1": "ON", "B2": "TRIPPED", ...}
    Runs inside a Flask app context so SQLAlchemy sessions work from any thread.
    """
    with app.app_context():
        room = _auto_discover(room_id, breaker_states)
        changed = False

        for label, new_status in breaker_states.items():
            if new_status not in ("ON", "TRIPPED", "UNKNOWN"):
                continue

            breaker = CircuitBreaker.query.filter_by(
                room_id=room_id, label=label
            ).first()
            if not breaker:
                continue

            old_status = breaker.status
            if new_status == old_status:
                continue

            if new_status == "TRIPPED" and old_status == "ON":
                breaker.status = new_status
                breaker.last_changed_at = datetime.utcnow()
                changed = True
                _create_alert(room_id, label)

            elif new_status == "ON" and old_status == "TRIPPED":
                resolve_row = Setting.query.filter_by(key="auto_resolve_on_reset").first()
                auto_resolve = not resolve_row or resolve_row.value.lower() != "false"

                if auto_resolve:
                    breaker.status = new_status
                    breaker.last_changed_at = datetime.utcnow()
                    changed = True
                    _auto_resolve(room_id, label)
                else:
                    # Manual-resolve mode: keep breaker TRIPPED in DB while an active
                    # alert exists, so the dashboard reflects the unresolved incident.
                    active = Alert.query.filter(
                        Alert.room_id == room_id,
                        Alert.breaker_label == label,
                        Alert.status.in_(["open", "acknowledged"]),
                    ).first()
                    if not active:
                        # Alert was already resolved — clear the breaker normally
                        breaker.status = new_status
                        breaker.last_changed_at = datetime.utcnow()
                        changed = True

            else:
                breaker.status = new_status
                breaker.last_changed_at = datetime.utcnow()
                changed = True

        if changed:
            db.session.commit()
            socketio.emit("breaker_update", room.to_dict())
            logger.info("Room %s updated — emitted breaker_update", room_id)


def _get_setting(key, default):
    row = Setting.query.filter_by(key=key).first()
    return row.value if row else default


def _create_alert(room_id, breaker_label):
    severity = _get_setting("trip_alert_severity", "critical").lower()
    alert = Alert(
        room_id=room_id,
        breaker_label=breaker_label,
        severity=severity,
        title="Breaker Tripped",
        summary=(
            f"Reed switch {breaker_label} opened in Room {room_id}. "
            "Circuit is disconnected."
        ),
        status="open",
        created_at=datetime.utcnow(),
    )
    db.session.add(alert)
    db.session.flush()  # populate alert.id before emitting
    socketio.emit("new_alert", alert.to_dict())
    logger.info("Alert created: room=%s breaker=%s", room_id, breaker_label)


def _auto_resolve(room_id, breaker_label):
    """Resolve any open alert for this breaker when it resets to ON."""
    open_alert = Alert.query.filter_by(
        room_id=room_id,
        breaker_label=breaker_label,
        status="open",
    ).first()
    if open_alert:
        open_alert.status = "resolved"
        open_alert.resolved_at = datetime.utcnow()
        socketio.emit("alert_resolved", {"id": f"AL-{open_alert.id:04d}"})
        logger.info("Auto-resolved alert %s (breaker reset)", open_alert.id)


def process_room_offline(app, room_id, elapsed_seconds: float):
    """
    Called by the heartbeat checker when an ESP32 has not sent a heartbeat within the
    configured timeout. Creates a warning alert if none already exists for this outage.
    """
    with app.app_context():
        room = Room.query.get(room_id)
        if not room:
            return
        # Avoid duplicate offline alerts — only create one per outage
        existing = Alert.query.filter_by(
            room_id=room_id,
            breaker_label="PI_OFFLINE",
            status="open",
        ).first()
        if existing:
            return

        alert = Alert(
            room_id=room_id,
            breaker_label="PI_OFFLINE",
            severity="warning",
            title="Room Node Offline",
            summary=(
                f"ESP32 in Room {room_id} has not sent a heartbeat for "
                f"{int(elapsed_seconds)}s. The room may have lost power or network."
            ),
            status="open",
            created_at=datetime.utcnow(),
        )
        db.session.add(alert)
        db.session.commit()
        socketio.emit("new_alert", alert.to_dict())
        logger.warning("Room %s ESP32 offline alert created (%.0fs gap)", room_id, elapsed_seconds)


def process_room_online(app, room_id):
    """
    Called by the heartbeat checker when an ESP32 that was previously silent resumes
    sending heartbeats. Auto-resolves any open offline alert for that room.
    """
    with app.app_context():
        open_alert = Alert.query.filter_by(
            room_id=room_id,
            breaker_label="PI_OFFLINE",
            status="open",
        ).first()
        if open_alert:
            open_alert.status = "resolved"
            open_alert.resolved_at = datetime.utcnow()
            db.session.commit()
            socketio.emit("alert_resolved", {"id": f"AL-{open_alert.id:04d}"})
            logger.info("Room %s ESP32 back online — offline alert resolved", room_id)
