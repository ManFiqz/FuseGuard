import json
from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity
from werkzeug.security import generate_password_hash
from extensions import db
from models import User
from utils import require_role

staff_bp = Blueprint("staff", __name__)

VALID_ROLES = {"manager", "technician", "frontdesk"}
MIN_PASSWORD_LEN = 6


def _validate_create(data: dict):
    errors = []
    name     = data.get("name", "").strip()
    email    = data.get("email", "").strip().lower()
    password = data.get("password", "")
    role     = data.get("role", "").lower()

    if not name:
        errors.append("Name is required")
    if not email:
        errors.append("Email is required")
    if not password:
        errors.append("Password is required")
    elif len(password) < MIN_PASSWORD_LEN:
        errors.append(f"Password must be at least {MIN_PASSWORD_LEN} characters")
    if role not in VALID_ROLES:
        errors.append(f"Role must be one of: {', '.join(VALID_ROLES)}")
    if email and User.query.filter_by(email=email).first():
        errors.append("That email address is already in use")
    return errors, name, email, password, role


@staff_bp.route("/api/staff", methods=["GET"])
@require_role("manager")
def list_staff():
    users = User.query.order_by(User.name).all()
    return jsonify([u.to_dict() for u in users])


@staff_bp.route("/api/staff", methods=["POST"])
@require_role("manager")
def create_staff():
    data = request.get_json(force=True) or {}
    floors = data.get("floors", [])

    errors, name, email, password, role = _validate_create(data)
    if errors:
        # 409 for duplicate email (already exists), 400 for other validation errors
        is_duplicate = any("already in use" in e for e in errors)
        return jsonify({"error": errors[0]}), (409 if is_duplicate else 400)

    user = User(
        name=name,
        email=email,
        password_hash=generate_password_hash(password),
        role=role,
        floor_assignments=json.dumps([int(f) for f in floors]),
    )
    db.session.add(user)
    db.session.commit()
    return jsonify(user.to_dict()), 201


@staff_bp.route("/api/staff/<int:user_id>", methods=["PATCH"])
@require_role("manager")
def update_staff(user_id):
    user = User.query.get_or_404(user_id)
    data = request.get_json(force=True) or {}

    if "name" in data:
        name = data["name"].strip()
        if not name:
            return jsonify({"error": "Name cannot be empty"}), 400
        user.name = name

    if "email" in data:
        email = data["email"].strip().lower()
        duplicate = User.query.filter_by(email=email).first()
        if duplicate and duplicate.id != user_id:
            return jsonify({"error": "That email address is already in use"}), 400
        user.email = email

    if "role" in data:
        role = data["role"].lower()
        if role not in VALID_ROLES:
            return jsonify({"error": f"Invalid role: {role}"}), 400
        user.role = role

    if "floors" in data:
        user.floor_assignments = json.dumps([int(f) for f in data["floors"]])

    if "password" in data and data["password"]:
        if len(data["password"]) < MIN_PASSWORD_LEN:
            return jsonify({"error": f"Password must be at least {MIN_PASSWORD_LEN} characters"}), 400
        user.password_hash = generate_password_hash(data["password"])

    db.session.commit()
    return jsonify(user.to_dict())


@staff_bp.route("/api/staff/<int:user_id>", methods=["DELETE"])
@require_role("manager")
def delete_staff(user_id):
    current_id = int(get_jwt_identity())
    if current_id == user_id:
        return jsonify({"error": "You cannot delete your own account"}), 400

    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    return jsonify({"deleted": user_id})
