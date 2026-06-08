"""
Shared pytest fixtures.

Run from the project root:
    cd backend && python -m pytest ../tests -v

Or install pytest in the backend venv and run:
    pytest tests/ -v  (from project root)
"""
import os
import sys
import json

# Override DATABASE_URL BEFORE backend modules are imported.
# dotenv's load_dotenv() won't overwrite vars already in the environment,
# so setting this first guarantees tests always use an isolated in-memory DB.
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ.setdefault("FLASK_ENV", "development")

# Make backend packages importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

import pytest
from werkzeug.security import generate_password_hash
from app import create_app
from extensions import db as _db
from models import Room, CircuitBreaker, User, Setting


@pytest.fixture(scope="function")
def app():
    """Fresh Flask app with an in-memory SQLite database for each test."""
    _app = create_app()
    # Belt-and-suspenders: force in-memory SQLite even if dotenv loaded first
    _app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    _app.config["TESTING"] = True
    _app.config["MQTT_BROKER_HOST"] = ""  # disable MQTT in tests

    with _app.app_context():
        _db.create_all()
        _seed_db()
        yield _app
        _db.session.remove()
        _db.drop_all()


def _seed_db():
    """Minimal seed: one room with 3 breakers, one manager user, default settings."""
    room = Room(id="101", floor=1, name="Room 101")
    _db.session.add(room)

    for label in ["B1", "B2", "B3"]:
        _db.session.add(CircuitBreaker(room_id="101", label=label, status="ON"))

    _db.session.add(User(
        name="Test Admin",
        email="admin@test.com",
        password_hash=generate_password_hash("password123"),
        role="manager",
        floor_assignments=json.dumps([1]),
    ))
    _db.session.add(User(
        name="Test Tech",
        email="tech@test.com",
        password_hash=generate_password_hash("password123"),
        role="technician",
        floor_assignments=json.dumps([1]),
    ))
    _db.session.add(User(
        name="Front Desk",
        email="desk@test.com",
        password_hash=generate_password_hash("password123"),
        role="frontdesk",
        floor_assignments=json.dumps([]),
    ))

    for key, value in [
        ("trip_alert_severity",       "critical"),
        ("auto_resolve_on_reset",     "true"),
        ("offline_alert_enabled",     "true"),
        ("heartbeat_timeout_seconds", "60"),
        ("alert_repeat_minutes",      "0"),
        ("hotel_name",                "Test Hotel"),
    ]:
        _db.session.add(Setting(key=key, value=value))

    _db.session.commit()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def manager_token(client):
    res = client.post("/api/auth/login", json={"email": "admin@test.com", "password": "password123"})
    return res.get_json()["access_token"]


@pytest.fixture
def tech_token(client):
    res = client.post("/api/auth/login", json={"email": "tech@test.com", "password": "password123"})
    return res.get_json()["access_token"]


@pytest.fixture
def desk_token(client):
    res = client.post("/api/auth/login", json={"email": "desk@test.com", "password": "password123"})
    return res.get_json()["access_token"]


@pytest.fixture
def auth(manager_token):
    return {"Authorization": f"Bearer {manager_token}"}
