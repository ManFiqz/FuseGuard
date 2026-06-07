from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from extensions import db
from models import Alert
from datetime import datetime

alerts_bp = Blueprint("alerts", __name__)


@alerts_bp.route("/api/alerts")
@jwt_required()
def alerts():
    status_filter = request.args.get("status", "open")
    query = Alert.query.order_by(Alert.created_at.desc())
    if status_filter != "all":
        query = query.filter_by(status=status_filter)
    return jsonify([a.to_dict() for a in query.all()])


@alerts_bp.route("/api/alerts/<int:alert_id>/acknowledge", methods=["PATCH"])
@jwt_required()
def acknowledge_alert(alert_id):
    alert = Alert.query.get_or_404(alert_id)
    if alert.status == "open":
        alert.status = "acknowledged"
        alert.acknowledged_at = datetime.utcnow()
        db.session.commit()
    return jsonify(alert.to_dict())


@alerts_bp.route("/api/alerts/<int:alert_id>/resolve", methods=["PATCH"])
@jwt_required()
def resolve_alert(alert_id):
    alert = Alert.query.get_or_404(alert_id)
    if alert.status in ("open", "acknowledged"):
        alert.status = "resolved"
        alert.resolved_at = datetime.utcnow()
        db.session.commit()
    return jsonify(alert.to_dict())
