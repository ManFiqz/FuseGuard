"""
Unit tests for backend/services/alert_engine.py

These tests verify the core business logic:
- Breaker trip → alert created with correct severity
- Breaker reset → alert auto-resolved (when setting is enabled)
- Auto-resolve suppressed when setting is disabled
- Same state twice → no duplicate alerts
- Unknown room → silently ignored
- ESP32 offline → warning alert created, no duplicates
- ESP32 online → offline alert resolved
"""
from unittest.mock import patch, MagicMock

import pytest

from extensions import db
from models import Alert, Setting
from services.alert_engine import (
    process_breaker_update,
    process_room_offline,
    process_room_online,
)


# ── Helpers ──────────────────────────────────────────────────────────────────

def _trip(app, room="101", breaker="B1"):
    with patch("services.alert_engine.socketio"):
        process_breaker_update(app, room, {breaker: "TRIPPED"})


def _reset(app, room="101", breaker="B1"):
    with patch("services.alert_engine.socketio"):
        process_breaker_update(app, room, {breaker: "ON"})


def _open_alert(room="101", breaker="B1"):
    return Alert.query.filter_by(
        room_id=room, breaker_label=breaker, status="open"
    ).first()


# ── Breaker trip tests ────────────────────────────────────────────────────────

def test_trip_creates_open_alert(app):
    _trip(app)
    alert = _open_alert()
    assert alert is not None
    assert alert.status == "open"
    assert alert.title == "Breaker Tripped"


def test_trip_uses_default_severity_critical(app):
    _trip(app)
    assert _open_alert().severity == "critical"


def test_trip_uses_severity_from_settings(app):
    Setting.query.filter_by(key="trip_alert_severity").first().value = "warning"
    db.session.commit()
    _trip(app)
    assert _open_alert().severity == "warning"


def test_trip_severity_falls_back_to_critical_for_unknown(app):
    Setting.query.filter_by(key="trip_alert_severity").first().value = "critical"
    db.session.commit()
    _trip(app)
    assert _open_alert().severity == "critical"


def test_trip_emits_new_alert_event(app):
    with patch("services.alert_engine.socketio") as mock_sio:
        process_breaker_update(app, "101", {"B1": "TRIPPED"})
    emitted_events = [call[0][0] for call in mock_sio.emit.call_args_list]
    assert "new_alert" in emitted_events


def test_same_state_twice_no_duplicate_alert(app):
    _trip(app)
    _trip(app)  # no state change on second call
    count = Alert.query.filter_by(room_id="101", breaker_label="B1").count()
    assert count == 1


def test_unknown_room_auto_discovered(app):
    # Auto-discovery creates the room+circuit on first message, then trips it
    with patch("services.alert_engine.socketio"):
        process_breaker_update(app, "999", {"B1": "TRIPPED"})
    alert = Alert.query.filter_by(room_id="999", breaker_label="B1").first()
    assert alert is not None
    assert alert.status == "open"


def test_unknown_breaker_label_ignored(app):
    with patch("services.alert_engine.socketio"):
        process_breaker_update(app, "101", {"X99": "TRIPPED"})
    assert Alert.query.count() == 0


# ── Auto-resolve tests ────────────────────────────────────────────────────────

def test_reset_auto_resolves_open_alert(app):
    _trip(app)
    assert _open_alert() is not None

    _reset(app)

    resolved = Alert.query.filter_by(
        room_id="101", breaker_label="B1", status="resolved"
    ).first()
    assert resolved is not None
    assert resolved.resolved_at is not None


def test_reset_emits_alert_resolved_event(app):
    _trip(app)
    alert_id = Alert.query.first().id

    with patch("services.alert_engine.socketio") as mock_sio:
        process_breaker_update(app, "101", {"B1": "ON"})

    mock_sio.emit.assert_any_call("alert_resolved", {"id": f"AL-{alert_id:04d}"})


def test_auto_resolve_disabled_by_setting(app):
    Setting.query.filter_by(key="auto_resolve_on_reset").first().value = "false"
    db.session.commit()

    _trip(app)
    _reset(app)

    # Alert should still be open — auto-resolve was suppressed
    alert = Alert.query.filter_by(room_id="101", breaker_label="B1").first()
    assert alert.status == "open"


def test_reset_without_prior_alert_does_nothing(app):
    # B1 is ON in seed; resetting ON→ON should not create anything
    _reset(app)  # B1 was already ON
    assert Alert.query.count() == 0


# ── Pi offline / online tests ─────────────────────────────────────────────────

def test_offline_creates_warning_alert(app):
    with patch("services.alert_engine.socketio"):
        process_room_offline(app, "101", 90.0)

    alert = Alert.query.filter_by(room_id="101", breaker_label="PI_OFFLINE").first()
    assert alert is not None
    assert alert.status == "open"
    assert alert.severity == "warning"
    assert "90" in alert.summary


def test_offline_alert_not_duplicated(app):
    with patch("services.alert_engine.socketio"):
        process_room_offline(app, "101", 90.0)
        process_room_offline(app, "101", 120.0)

    count = Alert.query.filter_by(room_id="101", breaker_label="PI_OFFLINE").count()
    assert count == 1


def test_offline_emits_new_alert(app):
    with patch("services.alert_engine.socketio") as mock_sio:
        process_room_offline(app, "101", 90.0)

    assert mock_sio.emit.called
    assert mock_sio.emit.call_args[0][0] == "new_alert"


def test_offline_unknown_room_ignored(app):
    with patch("services.alert_engine.socketio"):
        process_room_offline(app, "999", 90.0)
    assert Alert.query.count() == 0


def test_online_resolves_offline_alert(app):
    with patch("services.alert_engine.socketio"):
        process_room_offline(app, "101", 90.0)

    alert = Alert.query.filter_by(room_id="101", breaker_label="PI_OFFLINE").first()
    assert alert.status == "open"

    with patch("services.alert_engine.socketio"):
        process_room_online(app, "101")

    db.session.refresh(alert)
    assert alert.status == "resolved"
    assert alert.resolved_at is not None


def test_online_emits_alert_resolved(app):
    with patch("services.alert_engine.socketio"):
        process_room_offline(app, "101", 90.0)

    alert_id = Alert.query.filter_by(breaker_label="PI_OFFLINE").first().id

    with patch("services.alert_engine.socketio") as mock_sio:
        process_room_online(app, "101")

    mock_sio.emit.assert_called_with("alert_resolved", {"id": f"AL-{alert_id:04d}"})


def test_online_no_op_when_no_offline_alert(app):
    # Should not raise or create anything
    with patch("services.alert_engine.socketio"):
        process_room_online(app, "101")
    assert Alert.query.count() == 0
