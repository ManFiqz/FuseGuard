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
from models import Room, CircuitBreaker, Alert, User, Setting, IncidentReport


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
    "alert_repeat_minutes":      "0",
    "heartbeat_timeout_seconds": "60",
    "offline_alert_enabled":     "true",
}


def seed():
    application = create_app()
    with application.app_context():
        db.create_all()

        # ── Clear existing data (order respects FK constraints) ────────────────
        IncidentReport.query.delete()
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

        # ── Default staff users ───────────────────────────────────────────────
        staff_users = [
            {
                # example.com is reserved for documentation/testing (RFC 2606) —
                # mail to this domain is never delivered, so seeded notification
                # emails (e.g. report-rejected) can't accidentally reach a real
                # person who happens to own ecah@gmail.com.
                "name": "Ecah",
                "email": "ecah@example.com",
                "password": "tech123",
                "role": "technician",
                "floors": [1, 2, 3, 4],
            },
            {
                "name": "Hana",
                "email": "hana@example.com",
                "password": "front123",
                "role": "frontdesk",
                "floors": [1, 2, 3, 4],
            },
        ]
        staff_objs = {}
        for s in staff_users:
            user = User(
                name=s["name"],
                email=s["email"],
                password_hash=generate_password_hash(s["password"]),
                role=s["role"],
                floor_assignments=json.dumps(s["floors"]),
            )
            db.session.add(user)
            staff_objs[s["name"]] = user

        # ── Default system settings ───────────────────────────────────────────
        for key, value in DEFAULT_SETTINGS.items():
            db.session.add(Setting(key=key, value=value))

        # Flush so admin/staff users and rooms/breakers get real IDs before we
        # build incident reports that reference them via foreign keys.
        db.session.flush()

        technician = staff_objs["Ecah"]

        # ── Past (resolved) alerts + incident reports ──────────────────────────
        # These are NOT part of the 3 currently-open demo alerts above — they
        # represent history so the Incident Reports page and the per-breaker
        # maintenance history view both have realistic, varied content to show
        # without any manual data entry.
        past_incidents = [
            # Room 102 / B1 has had 3 prior trips — lets the breaker history
            # panel for 102/B1 show a real maintenance trend, and the room
            # already has an *open* demo alert on the same breaker too.
            {
                "room_id": "102", "breaker_label": "B1",
                "tripped_at": datetime.utcnow() - timedelta(days=30),
                "cause_category": "overload",
                "cause_detail": "Guest used two space heaters simultaneously.",
                "narrative": "Breaker B1 in Room 102 tripped overnight. Front desk reported "
                             "guest complaint of no power. Found two portable heaters plugged "
                             "into the same circuit.",
                "actions_taken": "Reset breaker, advised guest to use only one heater at a time, "
                                  "left a courtesy notice in the room.",
                "parts_used": None,
                "safety_observations": "No signs of scorching or damage at the outlet.",
                "recommendations": "Consider a dedicated circuit for room heaters on this floor.",
                "guest_impact": True,
                "guest_impact_notes": "Guest was without power for ~25 minutes overnight.",
                "downtime_minutes": 25,
                "status": "approved",
                "review_notes": "Reasonable root cause, approved.",
            },
            {
                "room_id": "102", "breaker_label": "B1",
                "tripped_at": datetime.utcnow() - timedelta(days=14),
                "cause_category": "wear_and_tear",
                "cause_detail": "Breaker contacts showing early signs of wear.",
                "narrative": "Same breaker tripped again under normal load (one heater, TV, "
                             "lamp). No obvious overload this time.",
                "actions_taken": "Reset breaker, tested with a multimeter — slightly elevated "
                                  "resistance across the contacts. Flagged for replacement.",
                "parts_used": None,
                "safety_observations": "Breaker housing warm to the touch after reset.",
                "recommendations": "Replace breaker B1 in Room 102 at next maintenance window.",
                "guest_impact": False,
                "guest_impact_notes": None,
                "downtime_minutes": 15,
                "status": "approved",
                "review_notes": "Good catch — schedule replacement.",
            },
            {
                "room_id": "102", "breaker_label": "B1",
                "tripped_at": datetime.utcnow() - timedelta(days=3),
                "cause_category": "equipment_failure",
                "cause_detail": "Breaker confirmed faulty.",
                "narrative": "Breaker B1 tripped within minutes of reset with no load attached, "
                             "confirming the breaker itself has failed rather than the circuit.",
                "actions_taken": "Swapped breaker B1 for a new unit from spares inventory. "
                                  "Tested under load — holding steady.",
                "parts_used": "1x 20A single-pole breaker (spares inventory)",
                "safety_observations": "Old breaker removed and disposed of safely.",
                "recommendations": "None — replacement resolved the issue.",
                "guest_impact": True,
                "guest_impact_notes": "Room was vacant during the repair, no guest impact.",
                "downtime_minutes": 40,
                "status": "pending_review",
                "review_notes": None,
            },
            # Room 305 / B2 — single past incident, currently has an open alert too.
            {
                "room_id": "305", "breaker_label": "B2",
                "tripped_at": datetime.utcnow() - timedelta(days=20),
                "cause_category": "water_moisture",
                "cause_detail": "Minor leak from the AC condensate line near the breaker box.",
                "narrative": "AC unit's condensate drain was clogged, causing water to drip "
                             "near the B2 circuit. Ground fault tripped the breaker.",
                "actions_taken": "Cleared the condensate line, dried the area, reset the "
                                  "breaker and confirmed AC was working normally.",
                "parts_used": None,
                "safety_observations": "No water reached any exposed wiring.",
                "recommendations": "Add condensate line cleaning to quarterly AC maintenance.",
                "guest_impact": True,
                "guest_impact_notes": "Guest temporarily without AC for about an hour.",
                "downtime_minutes": 60,
                "status": "rejected",
                "review_notes": "Please confirm with engineering whether the drain pan was also "
                                 "inspected before resubmitting — resubmit with that detail.",
            },
            # Room 201 / B3 — a closed-out incident on a room with no current open alert,
            # purely to add more variety/volume to the Incident Reports list.
            {
                "room_id": "201", "breaker_label": "B3",
                "tripped_at": datetime.utcnow() - timedelta(days=45),
                "cause_category": "short_circuit",
                "cause_detail": "Guest's personal power strip had a damaged internal wire.",
                "narrative": "Breaker B3 tripped immediately after a guest plugged in their own "
                             "power strip. Inspection found a frayed wire inside the strip.",
                "actions_taken": "Removed the faulty power strip, reset the breaker, confirmed "
                                  "the room's own outlets were undamaged.",
                "parts_used": None,
                "safety_observations": "No damage to in-wall wiring or outlets.",
                "recommendations": "Add a note to housekeeping to flag guest-brought power "
                                    "strips during room checks.",
                "guest_impact": True,
                "guest_impact_notes": "Guest's strip was confiscated and a replacement offered.",
                "downtime_minutes": 10,
                "status": "approved",
                "review_notes": "Approved, no further action needed.",
            },
            # Room 403 / B5 — another standalone incident for list variety.
            {
                "room_id": "403", "breaker_label": "B5",
                "tripped_at": datetime.utcnow() - timedelta(days=60),
                "cause_category": "human_error",
                "cause_detail": "Maintenance staff left a kettle running unattended during repairs.",
                "narrative": "During unrelated plumbing work in Room 403, a kettle plugged "
                             "into the kitchen circuit was left running and overloaded B5.",
                "actions_taken": "Unplugged the kettle, reset the breaker, briefed staff on "
                                  "appliance safety during maintenance visits.",
                "parts_used": None,
                "safety_observations": "No equipment damage.",
                "recommendations": "Remind maintenance staff not to leave appliances running "
                                    "unattended.",
                "guest_impact": False,
                "guest_impact_notes": None,
                "downtime_minutes": 8,
                "status": "approved",
                "review_notes": "Acknowledged, shared with the team.",
            },
        ]

        for i, inc in enumerate(past_incidents):
            alert = Alert(
                room_id=inc["room_id"],
                breaker_label=inc["breaker_label"],
                severity="critical",
                title="Breaker Tripped",
                summary=f"Reed switch {inc['breaker_label']} opened in Room {inc['room_id']}. "
                        f"Circuit is disconnected.",
                status="resolved",
                created_at=inc["tripped_at"],
            )
            db.session.add(alert)
            db.session.flush()  # assign alert.id before linking the report

            reviewed = inc["status"] != "pending_review"
            report = IncidentReport(
                alert_id=alert.id,
                room_id=inc["room_id"],
                breaker_label=inc["breaker_label"],
                cause_category=inc["cause_category"],
                cause_detail=inc["cause_detail"],
                narrative=inc["narrative"],
                actions_taken=inc["actions_taken"],
                parts_used=inc["parts_used"],
                safety_observations=inc["safety_observations"],
                recommendations=inc["recommendations"],
                guest_impact=inc["guest_impact"],
                guest_impact_notes=inc["guest_impact_notes"],
                downtime_minutes=inc["downtime_minutes"],
                submitted_by=technician.id,
                submitted_at=inc["tripped_at"] + timedelta(minutes=inc["downtime_minutes"] or 5),
                status=inc["status"],
                reviewed_by=admin.id if reviewed else None,
                reviewed_at=(inc["tripped_at"] + timedelta(days=1)) if reviewed else None,
                review_notes=inc["review_notes"],
            )
            db.session.add(report)

        db.session.commit()

        print(
            f"Seed complete — "
            f"{sum(len(r) for r in HOTEL_LAYOUT.values())} rooms, "
            f"{sum(len(r) for r in HOTEL_LAYOUT.values()) * len(BREAKER_LABELS)} breakers, "
            f"{len(demo_alerts)} open alerts, "
            f"{len(past_incidents)} resolved alerts with incident reports."
        )
        print(f"Admin login      email: muhdaimanafiq@gmail.com  password: {default_password}")
        for s in staff_users:
            print(f"{s['role'].capitalize():<11} login  email: {s['email']}  password: {s['password']}")


if __name__ == "__main__":
    seed()
