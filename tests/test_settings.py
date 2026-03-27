"""Tests for per-robot settings endpoints."""
from app.models.settings import DEFAULT_SETTINGS


# ---------------------------------------------------------------------------
# GET /robots/{id}/settings
# ---------------------------------------------------------------------------

class TestGetSettings:
    def test_returns_defaults_after_creation(self, client, created_robot):
        res = client.get(f"/api/v1/robots/{created_robot['id']}/settings")
        assert res.status_code == 200
        body = res.json()
        assert body["speed"] == DEFAULT_SETTINGS["speed"]
        assert body["mode"] == DEFAULT_SETTINGS["mode"]
        assert body["language"] == DEFAULT_SETTINGS["language"]
        assert body["volume"] == DEFAULT_SETTINGS["volume"]
        assert body["brightness"] == DEFAULT_SETTINGS["brightness"]
        assert body["sleep_timeout"] == DEFAULT_SETTINGS["sleep_timeout"]
        assert body["wifi_enabled"] == DEFAULT_SETTINGS["wifi_enabled"]

    def test_robot_id_in_response(self, client, created_robot):
        res = client.get(f"/api/v1/robots/{created_robot['id']}/settings")
        assert res.json()["robot_id"] == created_robot["id"]

    def test_unknown_robot_returns_404(self, client):
        assert client.get("/api/v1/robots/no-such-id/settings").status_code == 404


# ---------------------------------------------------------------------------
# PUT /robots/{id}/settings  (full replace)
# ---------------------------------------------------------------------------

class TestReplaceSettings:
    FULL_SETTINGS = {
        "speed": 80.0,
        "mode": "autonomous",
        "language": "tr-TR",
        "volume": 90,
        "brightness": 60,
        "sleep_timeout": 600,
        "wifi_enabled": False,
    }

    def test_replaces_all_fields(self, client, created_robot):
        res = client.put(
            f"/api/v1/robots/{created_robot['id']}/settings",
            json=self.FULL_SETTINGS,
        )
        assert res.status_code == 200
        body = res.json()
        for key, val in self.FULL_SETTINGS.items():
            assert body[key] == val

    def test_missing_field_returns_422(self, client, created_robot):
        partial = {k: v for k, v in self.FULL_SETTINGS.items() if k != "speed"}
        res = client.put(
            f"/api/v1/robots/{created_robot['id']}/settings", json=partial
        )
        assert res.status_code == 422

    def test_unknown_robot_returns_404(self, client):
        res = client.put("/api/v1/robots/no-such-id/settings", json=self.FULL_SETTINGS)
        assert res.status_code == 404

    def test_invalid_mode_returns_422(self, client, created_robot):
        bad = {**self.FULL_SETTINGS, "mode": "flying"}
        res = client.put(f"/api/v1/robots/{created_robot['id']}/settings", json=bad)
        assert res.status_code == 422

    def test_speed_above_max_returns_422(self, client, created_robot):
        bad = {**self.FULL_SETTINGS, "speed": 101.0}
        res = client.put(f"/api/v1/robots/{created_robot['id']}/settings", json=bad)
        assert res.status_code == 422

    def test_speed_below_min_returns_422(self, client, created_robot):
        bad = {**self.FULL_SETTINGS, "speed": -1.0}
        res = client.put(f"/api/v1/robots/{created_robot['id']}/settings", json=bad)
        assert res.status_code == 422

    def test_volume_above_max_returns_422(self, client, created_robot):
        bad = {**self.FULL_SETTINGS, "volume": 101}
        assert client.put(f"/api/v1/robots/{created_robot['id']}/settings", json=bad).status_code == 422

    def test_brightness_above_max_returns_422(self, client, created_robot):
        bad = {**self.FULL_SETTINGS, "brightness": 101}
        assert client.put(f"/api/v1/robots/{created_robot['id']}/settings", json=bad).status_code == 422

    def test_sleep_timeout_above_max_returns_422(self, client, created_robot):
        bad = {**self.FULL_SETTINGS, "sleep_timeout": 99999}
        assert client.put(f"/api/v1/robots/{created_robot['id']}/settings", json=bad).status_code == 422

    def test_boundary_values_accepted(self, client, created_robot):
        boundary = {
            "speed": 0.0,
            "mode": "manual",
            "language": "en",
            "volume": 0,
            "brightness": 100,
            "sleep_timeout": 0,
            "wifi_enabled": True,
        }
        res = client.put(f"/api/v1/robots/{created_robot['id']}/settings", json=boundary)
        assert res.status_code == 200


# ---------------------------------------------------------------------------
# PATCH /robots/{id}/settings  (partial update)
# ---------------------------------------------------------------------------

class TestPatchSettings:
    def test_patch_single_field(self, client, created_robot):
        res = client.patch(
            f"/api/v1/robots/{created_robot['id']}/settings", json={"speed": 99.0}
        )
        assert res.status_code == 200
        body = res.json()
        assert body["speed"] == 99.0
        # All other fields stay at defaults
        assert body["mode"] == DEFAULT_SETTINGS["mode"]
        assert body["volume"] == DEFAULT_SETTINGS["volume"]

    def test_patch_multiple_fields(self, client, created_robot):
        res = client.patch(
            f"/api/v1/robots/{created_robot['id']}/settings",
            json={"volume": 10, "mode": "manual"},
        )
        assert res.status_code == 200
        body = res.json()
        assert body["volume"] == 10
        assert body["mode"] == "manual"
        assert body["speed"] == DEFAULT_SETTINGS["speed"]  # unchanged

    def test_empty_patch_leaves_settings_unchanged(self, client, created_robot):
        res = client.patch(f"/api/v1/robots/{created_robot['id']}/settings", json={})
        assert res.status_code == 200
        body = res.json()
        assert body["speed"] == DEFAULT_SETTINGS["speed"]

    def test_unknown_robot_returns_404(self, client):
        assert client.patch("/api/v1/robots/no-id/settings", json={"speed": 10}).status_code == 404

    def test_invalid_field_value_returns_422(self, client, created_robot):
        res = client.patch(
            f"/api/v1/robots/{created_robot['id']}/settings", json={"speed": 200}
        )
        assert res.status_code == 422

    def test_patch_wifi_off(self, client, created_robot):
        res = client.patch(
            f"/api/v1/robots/{created_robot['id']}/settings", json={"wifi_enabled": False}
        )
        assert res.status_code == 200
        assert res.json()["wifi_enabled"] is False

    def test_patch_wifi_on(self, client, created_robot):
        # Turn it off first, then back on
        client.patch(f"/api/v1/robots/{created_robot['id']}/settings", json={"wifi_enabled": False})
        res = client.patch(
            f"/api/v1/robots/{created_robot['id']}/settings", json={"wifi_enabled": True}
        )
        assert res.status_code == 200
        assert res.json()["wifi_enabled"] is True

    def test_patch_wifi_false_does_not_affect_other_fields(self, client, created_robot):
        res = client.patch(
            f"/api/v1/robots/{created_robot['id']}/settings", json={"wifi_enabled": False}
        )
        body = res.json()
        assert body["speed"] == DEFAULT_SETTINGS["speed"]
        assert body["volume"] == DEFAULT_SETTINGS["volume"]

    def test_patch_wifi_invalid_type_returns_422(self, client, created_robot):
        # A list cannot be coerced to bool — Pydantic rejects it
        res = client.patch(
            f"/api/v1/robots/{created_robot['id']}/settings", json={"wifi_enabled": []}
        )
        assert res.status_code == 422


# ---------------------------------------------------------------------------
# POST /robots/{id}/settings/reset
# ---------------------------------------------------------------------------

class TestResetSettings:
    def test_reset_restores_defaults(self, client, created_robot):
        rid = created_robot["id"]
        # Change settings first
        client.put(
            f"/api/v1/robots/{rid}/settings",
            json={
                "speed": 99.0,
                "mode": "autonomous",
                "language": "fr-FR",
                "volume": 10,
                "brightness": 10,
                "sleep_timeout": 10,
                "wifi_enabled": False,
            },
        )
        # Reset
        res = client.post(f"/api/v1/robots/{rid}/settings/reset")
        assert res.status_code == 200
        body = res.json()
        assert body["speed"] == DEFAULT_SETTINGS["speed"]
        assert body["mode"] == DEFAULT_SETTINGS["mode"]
        assert body["volume"] == DEFAULT_SETTINGS["volume"]
        assert body["wifi_enabled"] == DEFAULT_SETTINGS["wifi_enabled"]

    def test_reset_unknown_robot_returns_404(self, client):
        assert client.post("/api/v1/robots/no-id/settings/reset").status_code == 404
