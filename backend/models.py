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
    severity = db.Column(db.String(10), nullable=False)   # warning | critical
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


class IncidentReport(db.Model):
    __tablename__ = "incident_reports"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    alert_id = db.Column(db.Integer, db.ForeignKey("alerts.id"), nullable=False, unique=True)
    room_id = db.Column(db.String(10), db.ForeignKey("rooms.id"), nullable=False)
    breaker_label = db.Column(db.String(20))

    # Root-cause classification — mirrors common electrical-incident report taxonomies
    # overload | short_circuit | ground_fault | equipment_failure | water_moisture |
    # wear_and_tear | external_power_event | human_error | unknown | other
    cause_category = db.Column(db.String(40), nullable=False)
    cause_detail = db.Column(db.Text)

    # Core narrative sections, modeled on real incident report structure
    narrative = db.Column(db.Text, nullable=False)          # what happened, in sequence
    actions_taken = db.Column(db.Text, nullable=False)      # corrective steps performed
    parts_used = db.Column(db.Text)                         # replaced/repaired components
    safety_observations = db.Column(db.Text)                # hazards found/mitigated
    recommendations = db.Column(db.Text)                    # follow-up / preventive action

    # Guest/operational impact
    guest_impact = db.Column(db.Boolean, default=False)
    guest_impact_notes = db.Column(db.Text)

    # Downtime tracking — useful for MTTR-style reporting
    downtime_minutes = db.Column(db.Integer)

    # JSON-encoded array of uploaded photo filenames, e.g. '["abc123.jpg"]'
    photos = db.Column(db.Text, default="[]")

    submitted_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)

    # pending_review | approved | rejected
    status = db.Column(db.String(20), nullable=False, default="pending_review")
    reviewed_by = db.Column(db.Integer, db.ForeignKey("users.id"))
    reviewed_at = db.Column(db.DateTime)
    review_notes = db.Column(db.Text)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    alert = db.relationship("Alert", backref=db.backref("incident_report", uselist=False))
    submitter = db.relationship("User", foreign_keys=[submitted_by])
    reviewer = db.relationship("User", foreign_keys=[reviewed_by])

    def to_dict(self):
        import json
        try:
            photo_list = json.loads(self.photos or "[]")
        except (ValueError, TypeError):
            photo_list = []
        return {
            "id": self.id,
            "alertId": f"AL-{self.alert_id:04d}",
            "room": self.room_id,
            "breaker": self.breaker_label,
            "causeCategory": self.cause_category,
            "causeDetail": self.cause_detail,
            "narrative": self.narrative,
            "actionsTaken": self.actions_taken,
            "partsUsed": self.parts_used,
            "safetyObservations": self.safety_observations,
            "recommendations": self.recommendations,
            "guestImpact": self.guest_impact,
            "guestImpactNotes": self.guest_impact_notes,
            "downtimeMinutes": self.downtime_minutes,
            "photos": photo_list,
            "submittedBy": self.submitter.name if self.submitter else None,
            "submittedById": self.submitted_by,
            "submittedAt": _time_ago(self.submitted_at),
            "status": self.status,
            "reviewedBy": self.reviewer.name if self.reviewer else None,
            "reviewedAt": _time_ago(self.reviewed_at) if self.reviewed_at else None,
            "reviewNotes": self.review_notes,
        }
