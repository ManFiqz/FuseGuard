"""
Core logic that runs whenever a reed switch state change arrives (via MQTT or simulator).
Mutates the DB and pushes Socket.IO events to all connected dashboard clients.
"""

import logging
from datetime import datetime
from extensions import db, socketio
from models import CircuitBreaker, Alert, Room

logger = logging.getLogger(__name__)


def process_breaker_update(app, room_id, breaker_states: dict):
    """
    breaker_states: {"B1": "ON", "B2": "TRIPPED", ...}
    Runs inside a Flask app context so SQLAlchemy sessions work from any thread.
    """
    with app.app_context():
        room = Room.query.get(room_id)
        if not room:
            logger.warning("Received update for unknown room %s — ignoring", room_id)
            return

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

            breaker.status = new_status
            breaker.last_changed_at = datetime.utcnow()
            changed = True

            if new_status == "TRIPPED" and old_status == "ON":
                _create_alert(room_id, label)

            elif new_status == "ON" and old_status == "TRIPPED":
                _auto_resolve(room_id, label)

        if changed:
            db.session.commit()
            # Push updated room state so the dashboard refreshes instantly
            socketio.emit("breaker_update", room.to_dict())
            logger.info("Room %s updated — emitted breaker_update", room_id)


def _create_alert(room_id, breaker_label):
    alert = Alert(
        room_id=room_id,
        breaker_label=breaker_label,
        severity="critical",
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
