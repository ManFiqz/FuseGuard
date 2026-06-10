"""
Run from the backend/ directory:
    python seed.py

Populates the database with demo rooms, breakers, alerts, and a default admin user.
Safe to re-run — clears existing data before inserting.
"""

import json
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash
from app import create_app
from extensions import db
from models import Room, CircuitBreaker, Alert, User, Setting


# ── Hotel layout: floor → list of room IDs ────────────────────────────────────
HOTEL_LAYOUT = {
    1: ["101", "102", "103", "104", "105", "106"],
    2: ["201", "202", "203", "204", "205", "206"],
    3: ["301", "302", "303", "304", "305", "306"],
    4: ["401", "402", "403", "404", "405", "406"],
}

# Breaker labels and default human-readable names
BREAKER_LABELS = ["B1", "B2", "B3", "B4", "B5", "B6"]
CIRCUIT_NAMES  = {
    "B1": "Lights",
    "B2": "AC",
    "B3": "Outlets",
    "B4": "Bathroom",
    "B5": "Kitchen",
    "B6": "Spare",
}

# Rooms that should start with a tripped breaker for demo purposes
DEMO_TRIPS = {
    "102": "B1",
    "305": "B2",
    "402": "B1",
}

DEFAULT_SETTINGS = {
    "hotel_name":                "FuseGuard Hotel",
    "trip_alert_severity":       "critical",
    "auto_resolve_on_reset":     "false",
    "alert_repeat_minutes":      "0",
    "heartbeat_timeout_seconds": "60",
    "offline_alert_enabled":     "true",
}


def seed():
    application = create_app()
    with application.app_context():
        db.create_all()

        # ── Clear existing data (order respects FK constraints) ────────────────
        Alert.query.delete()
        CircuitBreaker.query.delete()
        Room.query.delete()
        User.query.delete()
        Setting.query.delete()
        db.session.commit()
        print("Cleared existing data.")

        # ── Rooms & breakers ──────────────────────────────────────────────────
        for floor, room_ids in HOTEL_LAYOUT.items():
            for room_id in room_ids:
                room = Room(id=room_id, floor=floor, name=f"Room {room_id}")
                db.session.add(room)

                for label in BREAKER_LABELS:
                    tripped_label = DEMO_TRIPS.get(room_id)
                    status = "TRIPPED" if tripped_label == label else "ON"
                    breaker = CircuitBreaker(
                        room_id=room_id,
                        label=label,
                        name=CIRCUIT_NAMES.get(label),
                        status=status,
                        last_changed_at=datetime.utcnow(),
                    )
                    db.session.add(breaker)

        # ── Alerts for demo tripped rooms ─────────────────────────────────────
        demo_alerts = [
            {
                "room_id": "102",
                "breaker_label": "B1",
                "severity": "critical",
                "title": "Breaker Tripped",
                "summary": "Reed switch B1 opened in Room 102. Circuit is disconnected.",
                "created_at": datetime.utcnow() - timedelta(minutes=2),
            },
            {
                "room_id": "305",
                "breaker_label": "B2",
                "severity": "critical",
                "title": "Breaker Tripped",
                "summary": "Reed switch B2 opened in Room 305. Circuit is disconnected.",
                "created_at": datetime.utcnow() - timedelta(minutes=8),
            },
            {
                "room_id": "402",
                "breaker_label": "B1",
                "severity": "critical",
                "title": "Breaker Tripped",
                "summary": "Reed switch B1 opened in Room 402. Circuit is disconnected.",
                "created_at": datetime.utcnow() - timedelta(minutes=15),
            },
        ]

        for a in demo_alerts:
            db.session.add(Alert(status="open", **a))

        # ── Default admin user ────────────────────────────────────────────────
        default_password = "admin123"
        admin = User(
            name="Aiman Afiq",
            email="muhdaimanafiq@gmail.com",
            password_hash=generate_password_hash(default_password),
            role="manager",
            floor_assignments=json.dumps([1, 2, 3, 4]),
        )
        db.session.add(admin)

        # ── Default system settings ───────────────────────────────────────────
        for key, value in DEFAULT_SETTINGS.items():
            db.session.add(Setting(key=key, value=value))

        db.session.commit()

        print(
            f"Seed complete — "
            f"{sum(len(r) for r in HOTEL_LAYOUT.values())} rooms, "
            f"{sum(len(r) for r in HOTEL_LAYOUT.values()) * len(BREAKER_LABELS)} breakers, "
            f"{len(demo_alerts)} open alerts."
        )
        print(f"Admin login  email: muhdaimanafiq@gmail.com  password: {default_password}")


if __name__ == "__main__":
    seed()
