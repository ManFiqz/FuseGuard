import io
import json
import os
import uuid
from datetime import datetime

from flask import Blueprint, jsonify, request, send_from_directory, send_file
from flask_jwt_extended import jwt_required, get_jwt, get_jwt_identity
from werkzeug.utils import secure_filename

from extensions import db, socketio
from models import Alert, CircuitBreaker, IncidentReport, Room, User
from utils import require_role
from routes.alerts import _technician_room_ids
from services.notifications import notify_report_rejected

incidents_bp = Blueprint("incidents", __name__)

CAUSE_CATEGORIES = {
    "overload",
    "short_circuit",
    "ground_fault",
    "equipment_failure",
    "water_moisture",
    "wear_and_tear",
    "external_power_event",
    "human_error",
    "unknown",
    "other",
}

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads", "incident_photos")
ALLOWED_PHOTO_EXT = {"jpg", "jpeg", "png", "heic", "webp"}


def _ext_ok(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_PHOTO_EXT


@incidents_bp.route("/api/alerts/<int:alert_id>/report", methods=["POST"])
@jwt_required()
def submit_incident_report(alert_id):
    alert = Alert.query.get_or_404(alert_id)

    if alert.status == "resolved":
        return jsonify({"error": "Alert is already resolved."}), 400

    if IncidentReport.query.filter_by(alert_id=alert_id).first():
        return jsonify({"error": "A report already exists for this alert."}), 400

    data = request.get_json(silent=True) or {}

    cause_category = (data.get("causeCategory") or "").strip()
    narrative = (data.get("narrative") or "").strip()
    actions_taken = (data.get("actionsTaken") or "").strip()

    missing = []
    if cause_category not in CAUSE_CATEGORIES:
        missing.append("causeCategory")
    if not narrative:
        missing.append("narrative")
    if not actions_taken:
        missing.append("actionsTaken")
    if missing:
        return jsonify({"error": "Missing or invalid required fields.", "fields": missing}), 400

    report = IncidentReport(
        alert_id=alert.id,
        room_id=alert.room_id,
        breaker_label=alert.breaker_label,
        cause_category=cause_category,
        cause_detail=(data.get("causeDetail") or "").strip() or None,
        narrative=narrative,
        actions_taken=actions_taken,
        parts_used=(data.get("partsUsed") or "").strip() or None,
        safety_observations=(data.get("safetyObservations") or "").strip() or None,
        recommendations=(data.get("recommendations") or "").strip() or None,
        guest_impact=bool(data.get("guestImpact", False)),
        guest_impact_notes=(data.get("guestImpactNotes") or "").strip() or None,
        downtime_minutes=data.get("downtimeMinutes") if isinstance(data.get("downtimeMinutes"), int) else None,
        submitted_by=int(get_jwt_identity()),
        submitted_at=datetime.utcnow(),
        status="pending_review",
    )
    db.session.add(report)

    # Resolving the alert is part of the same atomic action as filing the report
    alert.status = "resolved"
    alert.resolved_at = datetime.utcnow()

    breaker = CircuitBreaker.query.filter_by(
        room_id=alert.room_id, label=alert.breaker_label
    ).first()
    if breaker and breaker.status == "TRIPPED":
        breaker.status = "ON"
        breaker.last_changed_at = datetime.utcnow()

    db.session.commit()

    room = Room.query.get(alert.room_id)
    if room:
        socketio.emit("breaker_update", room.to_dict())
    socketio.emit("alert_resolved", {"id": alert.to_dict()["id"]})
    socketio.emit("new_incident_report", report.to_dict())

    return jsonify({"alert": alert.to_dict(), "report": report.to_dict()}), 201


def _scope_query(query):
    """Technicians only see their own submitted reports; everyone else sees all."""
    claims = get_jwt()
    if claims.get("role") == "technician":
        query = query.filter(IncidentReport.submitted_by == int(get_jwt_identity()))
    return query


@incidents_bp.route("/api/incident-reports")
@jwt_required()
def list_incident_reports():
    status_filter = request.args.get("status", "all")
    room_filter = request.args.get("room", "").strip()

    query = IncidentReport.query.order_by(IncidentReport.submitted_at.desc())

    if status_filter != "all":
        query = query.filter_by(status=status_filter)
    if room_filter:
        query = query.filter(IncidentReport.room_id == room_filter)

    query = _scope_query(query)

    return jsonify([r.to_dict() for r in query.all()])


@incidents_bp.route("/api/rooms/<room_id>/breakers/<breaker_label>/history")
@jwt_required()
def breaker_maintenance_history(room_id, breaker_label):
    """Past incident reports filed against a specific breaker — maintenance history."""
    allowed_ids = _technician_room_ids()
    if allowed_ids is not None and room_id not in allowed_ids:
        return jsonify({"error": "Insufficient permissions"}), 403

    query = (
        IncidentReport.query
        .filter_by(room_id=room_id, breaker_label=breaker_label)
        .order_by(IncidentReport.submitted_at.desc())
    )
    reports = query.all()
    return jsonify({
        "room": room_id,
        "breaker": breaker_label,
        "count": len(reports),
        "reports": [r.to_dict() for r in reports],
    })


@incidents_bp.route("/api/incident-reports/<int:report_id>")
@jwt_required()
def get_incident_report(report_id):
    report = IncidentReport.query.get_or_404(report_id)
    claims = get_jwt()
    if claims.get("role") == "technician" and report.submitted_by != int(get_jwt_identity()):
        return jsonify({"error": "Insufficient permissions"}), 403
    return jsonify(report.to_dict())


@incidents_bp.route("/api/incident-reports/<int:report_id>/review", methods=["PATCH"])
@jwt_required()
@require_role("manager")
def review_incident_report(report_id):
    report = IncidentReport.query.get_or_404(report_id)
    data = request.get_json(silent=True) or {}
    decision = data.get("decision")

    if decision not in ("approved", "rejected"):
        return jsonify({"error": "decision must be 'approved' or 'rejected'"}), 400

    report.status = decision
    report.reviewed_by = int(get_jwt_identity())
    report.reviewed_at = datetime.utcnow()
    report.review_notes = (data.get("notes") or "").strip() or None
    db.session.commit()

    socketio.emit("incident_report_reviewed", report.to_dict())

    if decision == "rejected":
        # Best-effort email to the technician who filed the report — never let
        # a notification failure block the review itself.
        try:
            notify_report_rejected(report)
        except Exception:
            pass

    return jsonify(report.to_dict())


@incidents_bp.route("/api/incident-reports/<int:report_id>/export", methods=["GET"])
@jwt_required()
def export_incident_report(report_id):
    """Single-report PDF export for compliance / insurance handoffs."""
    report = IncidentReport.query.get_or_404(report_id)
    claims = get_jwt()
    if claims.get("role") == "technician" and report.submitted_by != int(get_jwt_identity()):
        return jsonify({"error": "Insufficient permissions"}), 403
    return _export_report_pdf(report)


def _export_report_pdf(report):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import cm
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet

    CAUSE_LABELS = {
        "overload": "Overload",
        "short_circuit": "Short circuit",
        "ground_fault": "Ground fault",
        "equipment_failure": "Equipment failure",
        "water_moisture": "Water / moisture intrusion",
        "wear_and_tear": "Wear and tear / aging component",
        "external_power_event": "External power event",
        "human_error": "Human error",
        "unknown": "Unknown / undetermined",
        "other": "Other",
    }

    d = report.to_dict()
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=1.8*cm, rightMargin=1.8*cm, topMargin=1.5*cm, bottomMargin=1.5*cm)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("FuseGuard — Incident Report", styles["Title"]))
    elements.append(Paragraph(f"{d['alertId']} · Room {d['room']}{' · ' + d['breaker'] if d.get('breaker') else ''}", styles["Normal"]))
    elements.append(Paragraph(f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M')} UTC", styles["Normal"]))
    elements.append(Spacer(1, 0.5*cm))

    field_style = TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#1F4E79")),
        ("TEXTCOLOR",  (0, 0), (0, -1), colors.white),
        ("FONTNAME",   (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE",   (0, 0), (-1, -1), 9),
        ("VALIGN",     (0, 0), (-1, -1), "TOP"),
        ("GRID",       (0, 0), (-1, -1), 0.4, colors.HexColor("#CCCCCC")),
        ("ROWBACKGROUNDS", (1, 0), (1, -1), [colors.white, colors.HexColor("#EBF5FB")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ])

    rows = [
        ["Status", (d["status"] or "").replace("_", " ").title()],
        ["Submitted by", f"{d.get('submittedBy') or 'Unknown'} ({d.get('submittedAt') or '—'})"],
        ["Cause category", CAUSE_LABELS.get(d["causeCategory"], d["causeCategory"])],
        ["Cause detail", d.get("causeDetail") or "—"],
        ["Narrative", d["narrative"]],
        ["Actions taken", d["actionsTaken"]],
        ["Parts used", d.get("partsUsed") or "—"],
        ["Safety observations", d.get("safetyObservations") or "—"],
        ["Recommendations", d.get("recommendations") or "—"],
        ["Estimated downtime", f"{d['downtimeMinutes']} min" if d.get("downtimeMinutes") is not None else "—"],
        ["Guest impact", (d.get("guestImpactNotes") or "Yes") if d.get("guestImpact") else "No"],
    ]
    if d["status"] != "pending_review":
        rows.append(["Reviewed by", f"{d.get('reviewedBy') or '—'} ({d.get('reviewedAt') or '—'})"])
        rows.append(["Review notes", d.get("reviewNotes") or "—"])

    table_data = [[Paragraph(r[0], styles["Normal"]), Paragraph(str(r[1]).replace("\n", "<br/>"), styles["Normal"])] for r in rows]
    t = Table(table_data, colWidths=[4*cm, 12.4*cm])
    t.setStyle(field_style)
    elements.append(t)

    doc.build(elements)
    buf.seek(0)
    filename = f"incident-report-{d['alertId']}.pdf"
    return send_file(buf, mimetype="application/pdf", as_attachment=True, download_name=filename)


@incidents_bp.route("/api/incident-reports/<int:report_id>/photos", methods=["POST"])
@jwt_required()
def upload_incident_photo(report_id):
    report = IncidentReport.query.get_or_404(report_id)
    claims = get_jwt()
    if claims.get("role") == "technician" and report.submitted_by != int(get_jwt_identity()):
        return jsonify({"error": "Insufficient permissions"}), 403

    if "photo" not in request.files:
        return jsonify({"error": "No photo file provided"}), 400

    file = request.files["photo"]
    if not file.filename or not _ext_ok(file.filename):
        return jsonify({"error": "Unsupported file type"}), 400

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    ext = file.filename.rsplit(".", 1)[1].lower()
    stored_name = f"{uuid.uuid4().hex}.{ext}"
    file.save(os.path.join(UPLOAD_DIR, secure_filename(stored_name)))

    try:
        photos = json.loads(report.photos or "[]")
    except (ValueError, TypeError):
        photos = []
    photos.append(stored_name)
    report.photos = json.dumps(photos)
    db.session.commit()

    return jsonify(report.to_dict()), 201


@incidents_bp.route("/api/incident-reports/photos/<filename>")
def get_incident_photo(filename):
    # Filenames are random UUIDs (assigned at upload time, never user-supplied),
    # so this is safe to serve without auth — same trust model as a static asset.
    # No @jwt_required() here because plain <img src> requests can't carry a
    # bearer token header.
    return send_from_directory(UPLOAD_DIR, secure_filename(filename))
