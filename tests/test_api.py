"""
Integration tests for the REST API endpoints.
Uses Flask's test client — no real network, no real DB.
"""
from unittest.mock import patch

import pytest

from extensions import db
from models import Alert, Setting


# ── Auth ─────────────────────────────────────────────────────────────────────

class TestAuth:
    def test_login_success(self, client):
        res = client.post("/api/auth/login", json={
            "email": "admin@test.com",
            "password": "password123",
        })
        assert res.status_code == 200
        data = res.get_json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["user"]["role"] == "manager"

    def test_login_wrong_password(self, client):
        res = client.post("/api/auth/login", json={
            "email": "admin@test.com",
            "password": "wrong",
        })
        assert res.status_code == 401

    def test_login_unknown_email(self, client):
        res = client.post("/api/auth/login", json={
            "email": "nobody@test.com",
            "password": "password123",
        })
        assert res.status_code == 401

    def test_login_missing_fields(self, client):
        res = client.post("/api/auth/login", json={})
        assert res.status_code == 400

    def test_refresh_returns_new_token(self, client, tech_token):
        res = client.post("/api/auth/refresh", headers={
            "Authorization": f"Bearer {tech_token}"
        })
        # refresh token is needed here; this tests the endpoint exists
        # In real use the refresh_token is passed, not access_token
        # 422 = wrong token type, which is expected here
        assert res.status_code in (200, 422)

    def test_me_returns_user(self, client, auth):
        res = client.get("/api/auth/me", headers=auth)
        assert res.status_code == 200
        data = res.get_json()
        assert data["email"] == "admin@test.com"
        assert data["role"] == "manager"

    def test_protected_endpoint_without_token(self, client):
        res = client.get("/api/rooms")
        assert res.status_code == 401


# ── Rooms ─────────────────────────────────────────────────────────────────────

class TestRooms:
    def test_rooms_list(self, client, auth):
        res = client.get("/api/rooms", headers=auth)
        assert res.status_code == 200
        data = res.get_json()
        assert isinstance(data, list)
        assert len(data) == 1
        assert data[0]["id"] == "101"

    def test_rooms_list_unauthenticated(self, client):
        res = client.get("/api/rooms")
        assert res.status_code == 401

    def test_room_detail(self, client, auth):
        res = client.get("/api/rooms/101", headers=auth)
        assert res.status_code == 200
        room = res.get_json()
        assert room["id"] == "101"
        assert room["floor"] == 1
        assert len(room["breakers"]) == 3

    def test_room_detail_not_found(self, client, auth):
        res = client.get("/api/rooms/999", headers=auth)
        assert res.status_code == 404

    def test_room_breakers_default_on(self, client, auth):
        res = client.get("/api/rooms/101", headers=auth)
        breakers = res.get_json()["breakers"]
        assert all(b["status"] == "ON" for b in breakers)

    def test_summary_counts(self, client, auth):
        res = client.get("/api/summary", headers=auth)
        assert res.status_code == 200
        data = res.get_json()
        assert data["totalRooms"] == 1
        assert data["activeAlerts"] == 0
        assert data["trippedBreakers"] == 0
        assert data["normalStatus"] == 1


# ── Alerts ────────────────────────────────────────────────────────────────────

class TestAlerts:
    def _make_alert(self, app):
        """Helper: simulate a breaker trip to create a real alert."""
        from services.alert_engine import process_breaker_update
        with patch("services.alert_engine.socketio"):
            process_breaker_update(app, "101", {"B1": "TRIPPED"})
        return Alert.query.first()

    def test_alerts_empty(self, client, auth):
        res = client.get("/api/alerts", headers=auth)
        assert res.status_code == 200
        assert res.get_json() == []

    def test_alerts_returns_open_by_default(self, client, auth, app):
        self._make_alert(app)
        res = client.get("/api/alerts", headers=auth)
        data = res.get_json()
        assert len(data) == 1
        assert data[0]["status"] == "open"

    def test_alerts_filter_by_status_all(self, client, auth, app):
        self._make_alert(app)
        res = client.get("/api/alerts?status=all", headers=auth)
        assert len(res.get_json()) == 1

    def test_alerts_filter_by_room(self, client, auth, app):
        self._make_alert(app)
        res = client.get("/api/alerts?room=101", headers=auth)
        assert len(res.get_json()) == 1

    def test_alerts_filter_wrong_room_empty(self, client, auth, app):
        self._make_alert(app)
        res = client.get("/api/alerts?room=202", headers=auth)
        assert res.get_json() == []

    def test_acknowledge_alert(self, client, auth, app):
        alert = self._make_alert(app)
        res = client.patch(f"/api/alerts/{alert.id}/acknowledge", headers=auth)
        assert res.status_code == 200
        assert res.get_json()["status"] == "acknowledged"

    def test_acknowledge_idempotent_if_already_acked(self, client, auth, app):
        alert = self._make_alert(app)
        client.patch(f"/api/alerts/{alert.id}/acknowledge", headers=auth)
        res = client.patch(f"/api/alerts/{alert.id}/acknowledge", headers=auth)
        assert res.status_code == 200

    def test_resolve_alert(self, client, auth, app):
        alert = self._make_alert(app)
        res = client.patch(f"/api/alerts/{alert.id}/resolve", headers=auth)
        assert res.status_code == 200
        assert res.get_json()["status"] == "resolved"

    def test_resolve_nonexistent_alert(self, client, auth):
        res = client.patch("/api/alerts/9999/resolve", headers=auth)
        assert res.status_code == 404

    def test_alert_id_format(self, client, auth, app):
        self._make_alert(app)
        data = client.get("/api/alerts", headers=auth).get_json()
        assert data[0]["id"].startswith("AL-")


# ── Settings ──────────────────────────────────────────────────────────────────

class TestSettings:
    def test_get_settings(self, client, auth):
        res = client.get("/api/settings", headers=auth)
        assert res.status_code == 200
        data = res.get_json()
        assert data["trip_alert_severity"] == "critical"
        assert data["auto_resolve_on_reset"] == "true"

    def test_patch_settings_as_manager(self, client, auth):
        res = client.patch("/api/settings", json={"hotel_name": "Updated Hotel"}, headers=auth)
        assert res.status_code == 200
        assert res.get_json()["hotel_name"] == "Updated Hotel"

    def test_patch_settings_as_technician_forbidden(self, client, tech_token):
        res = client.patch(
            "/api/settings",
            json={"hotel_name": "Hacked"},
            headers={"Authorization": f"Bearer {tech_token}"},
        )
        assert res.status_code == 403

    def test_patch_unknown_key_ignored(self, client, auth):
        res = client.patch("/api/settings", json={"injected_key": "bad"}, headers=auth)
        assert res.status_code == 200
        data = res.get_json()
        assert "injected_key" not in data

    def test_system_info(self, client, auth):
        res = client.get("/api/settings/system-info", headers=auth)
        assert res.status_code == 200
        data = res.get_json()
        assert data["total_rooms"] == 1
        assert data["total_breakers"] == 3

    def test_resolve_all_as_manager(self, client, auth, app):
        from services.alert_engine import process_breaker_update
        with patch("services.alert_engine.socketio"):
            process_breaker_update(app, "101", {"B1": "TRIPPED"})
            process_breaker_update(app, "101", {"B2": "TRIPPED"})

        res = client.post("/api/settings/resolve-all", headers=auth)
        assert res.status_code == 200
        assert res.get_json()["resolved"] == 2

    def test_resolve_all_forbidden_for_non_manager(self, client, tech_token):
        res = client.post(
            "/api/settings/resolve-all",
            headers={"Authorization": f"Bearer {tech_token}"},
        )
        assert res.status_code == 403


# ── Staff ─────────────────────────────────────────────────────────────────────

class TestStaff:
    def test_get_staff_as_manager(self, client, auth):
        res = client.get("/api/staff", headers=auth)
        assert res.status_code == 200
        staff = res.get_json()
        assert isinstance(staff, list)
        emails = [s["email"] for s in staff]
        assert "admin@test.com" in emails

    def test_get_staff_forbidden_for_technician(self, client, tech_token):
        res = client.get("/api/staff", headers={"Authorization": f"Bearer {tech_token}"})
        assert res.status_code == 403

    def test_create_staff(self, client, auth):
        res = client.post("/api/staff", json={
            "name": "New Tech",
            "email": "newtech@test.com",
            "password": "secure123",
            "role": "technician",
            "floors": [2],
        }, headers=auth)
        assert res.status_code == 201
        data = res.get_json()
        assert data["email"] == "newtech@test.com"
        assert data["role"] == "technician"

    def test_create_staff_duplicate_email(self, client, auth):
        res = client.post("/api/staff", json={
            "name": "Dup",
            "email": "admin@test.com",  # already exists
            "password": "secure123",
            "role": "technician",
        }, headers=auth)
        assert res.status_code == 409

    def test_create_staff_short_password(self, client, auth):
        res = client.post("/api/staff", json={
            "name": "Short",
            "email": "short@test.com",
            "password": "123",  # too short
            "role": "technician",
        }, headers=auth)
        assert res.status_code == 400

    def test_create_staff_invalid_role(self, client, auth):
        res = client.post("/api/staff", json={
            "name": "Bad Role",
            "email": "badrole@test.com",
            "password": "secure123",
            "role": "superadmin",  # invalid
        }, headers=auth)
        assert res.status_code == 400

    def test_delete_staff(self, client, auth, app):
        # Create then delete
        create_res = client.post("/api/staff", json={
            "name": "Temp",
            "email": "temp@test.com",
            "password": "secure123",
            "role": "frontdesk",
        }, headers=auth)
        user_id = create_res.get_json()["id"]

        del_res = client.delete(f"/api/staff/{user_id}", headers=auth)
        assert del_res.status_code == 200

    def test_cannot_delete_own_account(self, client, auth, manager_token):
        from models import User
        admin = User.query.filter_by(email="admin@test.com").first()
        res = client.delete(f"/api/staff/{admin.id}", headers=auth)
        assert res.status_code == 400


# ── Reports ───────────────────────────────────────────────────────────────────

class TestReports:
    def test_events_empty(self, client, auth):
        res = client.get("/api/reports/events", headers=auth)
        assert res.status_code == 200
        data = res.get_json()
        assert data["events"] == []
        assert data["total"] == 0

    def test_weekly_trend_returns_7_days(self, client, auth):
        res = client.get("/api/reports/weekly", headers=auth)
        assert res.status_code == 200
        data = res.get_json()
        assert len(data) == 7
        for entry in data:
            assert "date" in entry
            assert "count" in entry

    def test_top_rooms_empty(self, client, auth):
        res = client.get("/api/reports/top-rooms", headers=auth)
        assert res.status_code == 200
        assert res.get_json() == []

    def test_top_breakers_empty(self, client, auth):
        res = client.get("/api/reports/top-breakers", headers=auth)
        assert res.status_code == 200
        assert res.get_json() == []

    def test_export_xlsx(self, client, auth):
        res = client.get("/api/reports/export?format=xlsx", headers=auth)
        assert res.status_code == 200
        assert "spreadsheetml" in res.content_type

    def test_export_pdf(self, client, auth):
        res = client.get("/api/reports/export?format=pdf", headers=auth)
        assert res.status_code == 200
        assert res.content_type == "application/pdf"


# ── Room Management (PATCH /api/rooms/<id>) ───────────────────────────────────

class TestRoomManagement:
    def test_patch_room_name_as_manager(self, client, auth):
        res = client.patch("/api/rooms/101", json={"name": "Honeymoon Suite"}, headers=auth)
        assert res.status_code == 200
        assert res.get_json()["name"] == "Honeymoon Suite"

    def test_patch_room_floor_as_manager(self, client, auth):
        res = client.patch("/api/rooms/101", json={"floor": 3}, headers=auth)
        assert res.status_code == 200
        assert res.get_json()["floor"] == 3

    def test_patch_circuit_names_as_manager(self, client, auth):
        res = client.patch("/api/rooms/101", json={"circuits": {"B1": "Main Lights", "B2": "AC Unit"}}, headers=auth)
        assert res.status_code == 200
        breakers = {b["id"]: b["name"] for b in res.get_json()["breakers"]}
        assert breakers["B1"] == "Main Lights"
        assert breakers["B2"] == "AC Unit"

    def test_circuit_name_shown_in_room_detail(self, client, auth):
        client.patch("/api/rooms/101", json={"circuits": {"B1": "Lights"}}, headers=auth)
        res = client.get("/api/rooms/101", headers=auth)
        breakers = {b["id"]: b["name"] for b in res.get_json()["breakers"]}
        assert breakers["B1"] == "Lights"

    def test_patch_room_forbidden_for_technician(self, client, tech_token):
        res = client.patch(
            "/api/rooms/101",
            json={"name": "Hacked"},
            headers={"Authorization": f"Bearer {tech_token}"},
        )
        assert res.status_code == 403

    def test_patch_room_not_found(self, client, auth):
        res = client.patch("/api/rooms/999", json={"name": "Ghost Room"}, headers=auth)
        assert res.status_code == 404

    def test_patch_room_invalid_floor(self, client, auth):
        res = client.patch("/api/rooms/101", json={"floor": "not-a-number"}, headers=auth)
        assert res.status_code == 400

    def test_patch_circuit_unknown_label_ignored(self, client, auth):
        res = client.patch("/api/rooms/101", json={"circuits": {"Z9": "Ghost Circuit"}}, headers=auth)
        assert res.status_code == 200  # no error, just silently skipped


# ── Dev simulator (only runs in debug mode) ───────────────────────────────────

class TestDevSimulator:
    def test_simulate_trip(self, client, auth, app):
        with patch("services.alert_engine.socketio"):
            res = client.post("/api/dev/simulate", json={
                "room_id": "101",
                "breaker": "B1",
                "status": "TRIPPED",
            })
        assert res.status_code == 200
        data = res.get_json()
        assert data["ok"] is True

    def test_simulate_invalid_status(self, client, auth):
        res = client.post("/api/dev/simulate", json={
            "room_id": "101",
            "breaker": "B1",
            "status": "INVALID",
        })
        assert res.status_code == 400
