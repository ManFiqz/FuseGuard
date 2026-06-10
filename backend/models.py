from datetime import datetime
from extensions import db


# ──────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────

def _time_ago(dt):
    """Return a human-readable relative time string."""
    if not dt:
        return "—"
    delta = datetime.utcnow() - dt
    seconds = int(delta.total_seconds())
    if seconds < 60:
        return f"{seconds}s ago"
    if seconds < 3600:
        return f"{seconds // 60} min ago"
    return f"{seconds // 3600}h ago"


# ──────────────────────────────────────────────
# Models
# ──────────────────────────────────────────────

class Room(db.Model):
    __tablename__ = "rooms"

    # Room number as string (e.g. "101", "212")
    id = db.Column(db.String(10), primary_key=True)
    floor = db.Column(db.Integer, nullable=False)
    name = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    breakers = db.relationship(
        "CircuitBreaker",
        backref="room",
        lazy="joined",          # always fetch breakers in the same query
        cascade="all, delete-orphan",
    )
    alerts = db.relationship("Alert", backref="room", lazy="select")

    def to_dict(self):
        breaker_list = [b.to_dict() for b in self.breakers]
        has_tripped = any(b["status"] == "TRIPPED" for b in breaker_list)
        status = "Tripped" if has_tripped else "Normal"

        latest_change = max(
            (b.last_changed_at for b in self.breakers if b.last_changed_at),
            default=None,
        )
        return {
            "id": self.id,
            "floor": self.floor,
            "name": self.name or f"Room {self.id}",
            "status": status,
            "breakers": breaker_list,
            "lastUpdated": _time_ago(latest_change),
        }


class CircuitBreaker(db.Model):
    __tablename__ = "circuit_breakers"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    room_id = db.Column(db.String(10), db.ForeignKey("rooms.id"), nullable=False)
    # Hardware label, e.g. "B1", "B2"
    label = db.Column(db.String(20), nullable=False)
    # Human-readable name shown on dashboard, e.g. "Lights", "AC"
    name = db.Column(db.String(100))
    # Reed switch state: ON | TRIPPED | UNKNOWN
    status = db.Column(db.String(10), nullable=False, default="UNKNOWN")
    last_changed_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.label,
            "name": self.name or self.label,
            "status": self.status,
        }


class Alert(db.Model):
    __tablename__ = "alerts"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    room_id = db.Column(db.String(10), db.ForeignKey("rooms.id"), nullable=False)
    # Which breaker triggered this alert (nullable for manual/system alerts)
    breaker_label = db.Column(db.String(20))
    severity = db.Column(db.String(10), nullable=False)   # info | warning | critical
    title = db.Column(db.String(200), nullable=False)
    summary = db.Column(db.Text)
    status = db.Column(db.String(20), nullable=False, default="open")  # open | acknowledged | resolved
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    acknowledged_at = db.Column(db.DateTime)
    resolved_at = db.Column(db.DateTime)

    def to_dict(self):
        return {
            "id": f"AL-{self.id:04d}",
            "room": self.room_id,
            "breaker": self.breaker_label,
            "severity": self.severity.capitalize(),
            "title": self.title,
            "summary": self.summary,
            "status": self.status,
            "time": _time_ago(self.created_at),
        }


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(200), unique=True, nullable=False)
    password_hash = db.Column(db.String(256))
    # manager | technician | frontdesk
    role = db.Column(db.String(20), nullable=False, default="technician")
    # Stored as a JSON string, e.g. "[1, 2, 3]"
    floor_assignments = db.Column(db.Text, default="[]")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        import json
        try:
            floors = json.loads(self.floor_assignments or "[]")
        except (ValueError, TypeError):
            floors = []
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "floors": floors,
        }


class Setting(db.Model):
    __tablename__ = "settings"

    key = db.Column(db.String(100), primary_key=True)
    value = db.Column(db.Text)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
