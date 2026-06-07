import io
from datetime import datetime
from flask import Blueprint, jsonify, request, send_file
from flask_jwt_extended import jwt_required
from sqlalchemy import func, case
from extensions import db
from models import Alert, Room

reports_bp = Blueprint("reports", __name__)


# ── Event ledger ──────────────────────────────────────────────────────────────

@reports_bp.route("/api/reports/events")
@jwt_required()
def events():
    page     = max(1, int(request.args.get("page", 1)))
    per_page = min(50, int(request.args.get("per_page", 20)))
    room_filter = request.args.get("room", "").strip()

    query = Alert.query.order_by(Alert.created_at.desc())
    if room_filter:
        query = query.filter(Alert.room_id == room_filter)

    paginated = query.paginate(page=page, per_page=per_page, error_out=False)
    return jsonify({
        "events": [a.to_dict() for a in paginated.items],
        "total":  paginated.total,
        "pages":  paginated.pages,
        "page":   page,
    })


# ── Recurring issue analytics ─────────────────────────────────────────────────

@reports_bp.route("/api/reports/top-rooms")
@jwt_required()
def top_rooms():
    """Rooms ranked by total number of alerts (all time)."""
    rows = (
        db.session.query(
            Alert.room_id,
            func.count(Alert.id).label("total"),
            func.sum(case((Alert.status == "open", 1), else_=0)).label("open"),
            func.sum(case((Alert.status == "resolved", 1), else_=0)).label("resolved"),
        )
        .group_by(Alert.room_id)
        .order_by(func.count(Alert.id).desc())
        .limit(10)
        .all()
    )
    return jsonify([
        {
            "room":     r.room_id,
            "total":    r.total,
            "open":     r.open or 0,
            "resolved": r.resolved or 0,
        }
        for r in rows
    ])


@reports_bp.route("/api/reports/top-breakers")
@jwt_required()
def top_breakers():
    """Individual breakers ranked by total trip count (all time)."""
    rows = (
        db.session.query(
            Alert.room_id,
            Alert.breaker_label,
            func.count(Alert.id).label("total"),
        )
        .filter(Alert.breaker_label.isnot(None))
        .group_by(Alert.room_id, Alert.breaker_label)
        .order_by(func.count(Alert.id).desc())
        .limit(10)
        .all()
    )
    return jsonify([
        {"room": r.room_id, "breaker": r.breaker_label, "total": r.total}
        for r in rows
    ])


# ── Weekly trend ─────────────────────────────────────────────────────────────

@reports_bp.route("/api/reports/weekly")
@jwt_required()
def weekly_trend():
    """Alert counts per day for the last 7 days."""
    from datetime import date, timedelta
    today = date.today()
    counts = {str(today - timedelta(days=i)): 0 for i in range(6, -1, -1)}

    rows = (
        db.session.query(
            func.date(Alert.created_at).label("day"),
            func.count(Alert.id).label("count"),
        )
        .filter(Alert.created_at >= today - timedelta(days=6))
        .group_by(func.date(Alert.created_at))
        .all()
    )
    for r in rows:
        key = str(r.day)
        if key in counts:
            counts[key] = r.count

    return jsonify([{"date": d, "count": c} for d, c in counts.items()])


# ── Export ────────────────────────────────────────────────────────────────────

@reports_bp.route("/api/reports/export")
@jwt_required()
def export_report():
    fmt = request.args.get("format", "xlsx").lower()
    if fmt == "pdf":
        return _export_pdf()
    return _export_xlsx()


def _all_alerts():
    return Alert.query.order_by(Alert.created_at.desc()).all()


def _export_xlsx():
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment

    wb = Workbook()

    # ── Sheet 1: Event Ledger ─────────────────────────────────────────────
    ws1 = wb.active
    ws1.title = "Event Ledger"
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill("solid", fgColor="1F4E79")

    cols = ["Alert ID", "Room", "Breaker", "Severity", "Title", "Status", "Date & Time"]
    for col, title in enumerate(cols, 1):
        cell = ws1.cell(row=1, column=col, value=title)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center")

    for row, a in enumerate(_all_alerts(), 2):
        ws1.append([
            f"AL-{a.id:04d}",
            a.room_id,
            a.breaker_label or "—",
            a.severity.capitalize(),
            a.title,
            a.status.capitalize(),
            a.created_at.strftime("%Y-%m-%d %H:%M") if a.created_at else "—",
        ])

    for col in ws1.columns:
        ws1.column_dimensions[col[0].column_letter].width = 18

    # ── Sheet 2: Top Problem Rooms ────────────────────────────────────────
    ws2 = wb.create_sheet("Problem Rooms")
    ws2.append(["Room", "Total Trips", "Open", "Resolved"])
    for cell in ws2[1]:
        cell.font = Font(bold=True)

    rows = (
        db.session.query(
            Alert.room_id,
            func.count(Alert.id).label("total"),
            func.sum(case((Alert.status == "open", 1), else_=0)).label("open"),
            func.sum(case((Alert.status == "resolved", 1), else_=0)).label("resolved"),
        )
        .group_by(Alert.room_id)
        .order_by(func.count(Alert.id).desc())
        .all()
    )
    for r in rows:
        ws2.append([r.room_id, r.total, r.open or 0, r.resolved or 0])

    # ── Sheet 3: Top Problem Breakers ─────────────────────────────────────
    ws3 = wb.create_sheet("Problem Breakers")
    ws3.append(["Room", "Breaker", "Total Trips"])
    for cell in ws3[1]:
        cell.font = Font(bold=True)

    brows = (
        db.session.query(
            Alert.room_id,
            Alert.breaker_label,
            func.count(Alert.id).label("total"),
        )
        .filter(Alert.breaker_label.isnot(None))
        .group_by(Alert.room_id, Alert.breaker_label)
        .order_by(func.count(Alert.id).desc())
        .all()
    )
    for r in brows:
        ws3.append([r.room_id, r.breaker_label, r.total])

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    filename = f"fuseguard-report-{datetime.utcnow().strftime('%Y%m%d')}.xlsx"
    return send_file(
        buf,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name=filename,
    )


def _export_pdf():
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib import colors
    from reportlab.lib.units import cm
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4), leftMargin=1.5*cm, rightMargin=1.5*cm, topMargin=1.5*cm, bottomMargin=1.5*cm)
    styles = getSampleStyleSheet()
    elements = []

    # Title
    elements.append(Paragraph("FuseGuard — Maintenance Report", styles["Title"]))
    elements.append(Paragraph(f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M')} UTC", styles["Normal"]))
    elements.append(Spacer(1, 0.5*cm))

    header_style = TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E79")),
        ("TEXTCOLOR",  (0, 0), (-1, 0), colors.white),
        ("FONTNAME",   (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",   (0, 0), (-1, 0), 9),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#EBF5FB")]),
        ("FONTSIZE",   (0, 1), (-1, -1), 8),
        ("GRID",       (0, 0), (-1, -1), 0.4, colors.HexColor("#CCCCCC")),
        ("VALIGN",     (0, 0), (-1, -1), "MIDDLE"),
        ("ROWHEIGHT",  (0, 0), (-1, -1), 16),
    ])

    # Event Ledger
    elements.append(Paragraph("Event Ledger", styles["Heading2"]))
    alert_data = [["Alert ID", "Room", "Breaker", "Severity", "Title", "Status", "Date & Time"]]
    for a in _all_alerts():
        alert_data.append([
            f"AL-{a.id:04d}", a.room_id, a.breaker_label or "—",
            a.severity.capitalize(), a.title[:40], a.status.capitalize(),
            a.created_at.strftime("%Y-%m-%d %H:%M") if a.created_at else "—",
        ])
    t = Table(alert_data, colWidths=[2.2*cm, 1.8*cm, 2*cm, 2.2*cm, 7*cm, 2.5*cm, 4*cm])
    t.setStyle(header_style)
    elements.append(t)
    elements.append(Spacer(1, 0.6*cm))

    # Top Problem Rooms
    elements.append(Paragraph("Most Affected Rooms", styles["Heading2"]))
    room_rows = (
        db.session.query(Alert.room_id, func.count(Alert.id).label("total"))
        .group_by(Alert.room_id).order_by(func.count(Alert.id).desc()).all()
    )
    room_data = [["Room", "Total Trips"]] + [[r.room_id, r.total] for r in room_rows]
    t2 = Table(room_data, colWidths=[4*cm, 4*cm])
    t2.setStyle(header_style)
    elements.append(t2)
    elements.append(Spacer(1, 0.6*cm))

    # Top Problem Breakers
    elements.append(Paragraph("Most Affected Breakers", styles["Heading2"]))
    brk_rows = (
        db.session.query(Alert.room_id, Alert.breaker_label, func.count(Alert.id).label("total"))
        .filter(Alert.breaker_label.isnot(None))
        .group_by(Alert.room_id, Alert.breaker_label)
        .order_by(func.count(Alert.id).desc()).all()
    )
    brk_data = [["Room", "Breaker", "Total Trips"]] + [[r.room_id, r.breaker_label, r.total] for r in brk_rows]
    t3 = Table(brk_data, colWidths=[4*cm, 4*cm, 4*cm])
    t3.setStyle(header_style)
    elements.append(t3)

    doc.build(elements)
    buf.seek(0)
    filename = f"fuseguard-report-{datetime.utcnow().strftime('%Y%m%d')}.pdf"
    return send_file(buf, mimetype="application/pdf", as_attachment=True, download_name=filename)
