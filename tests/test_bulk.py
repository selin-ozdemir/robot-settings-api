"""Tests for bulk settings endpoints."""
from app.models.settings import DEFAULT_SETTINGS


# ---------------------------------------------------------------------------
# PATCH /settings/bulk
# ---------------------------------------------------------------------------

class TestBulkPatch:
    def test_updates_all_listed_robots(self, client, two_robots):
        ids = [r["id"] for r in two_robots]
        res = client.patch(
            "/api/v1/settings/bulk",
            json={"robot_ids": ids, "settings": {"speed": 75.0, "mode": "autonomous"}},
        )
        assert res.status_code == 200
        body = res.json()
        assert body["updated_count"] == 2
        assert set(body["succeeded"]) == set(ids)
        assert body["failed"] == []

    def test_settings_are_actually_updated(self, client, two_robots):
        ids = [r["id"] for r in two_robots]
        client.patch(
            "/api/v1/settings/bulk",
            json={"robot_ids": ids, "settings": {"volume": 5}},
        )
        for rid in ids:
            s = client.get(f"/api/v1/robots/{rid}/settings").json()
            assert s["volume"] == 5

    def test_partial_success_unknown_id(self, client, created_robot):
        res = client.patch(
            "/api/v1/settings/bulk",
            json={
                "robot_ids": [created_robot["id"], "unknown-id"],
                "settings": {"speed": 60.0},
            },
        )
        assert res.status_code == 200
        body = res.json()
        assert body["updated_count"] == 1
        assert created_robot["id"] in body["succeeded"]
        assert len(body["failed"]) == 1
        assert body["failed"][0]["robot_id"] == "unknown-id"

    def test_all_unknown_ids_returns_zero_updated(self, client):
        res = client.patch(
            "/api/v1/settings/bulk",
            json={"robot_ids": ["bad-1", "bad-2"], "settings": {"speed": 10.0}},
        )
        assert res.status_code == 200
        body = res.json()
        assert body["updated_count"] == 0
        assert body["succeeded"] == []
        assert len(body["failed"]) == 2

    def test_empty_robot_ids_returns_422(self, client):
        res = client.patch(
            "/api/v1/settings/bulk",
            json={"robot_ids": [], "settings": {"speed": 10.0}},
        )
        assert res.status_code == 422

    def test_invalid_setting_value_returns_422(self, client, created_robot):
        res = client.patch(
            "/api/v1/settings/bulk",
            json={
                "robot_ids": [created_robot["id"]],
                "settings": {"speed": 999},  # out of range
            },
        )
        assert res.status_code == 422

    def test_unchanged_fields_stay_at_previous_value(self, client, created_robot):
        rid = created_robot["id"]
        # First set a custom brightness
        client.patch(f"/api/v1/robots/{rid}/settings", json={"brightness": 20})
        # Bulk patch only speed
        client.patch(
            "/api/v1/settings/bulk",
            json={"robot_ids": [rid], "settings": {"speed": 88.0}},
        )
        s = client.get(f"/api/v1/robots/{rid}/settings").json()
        assert s["brightness"] == 20  # untouched
        assert s["speed"] == 88.0


# ---------------------------------------------------------------------------
# POST /settings/bulk/reset
# ---------------------------------------------------------------------------

class TestBulkReset:
    def test_resets_all_listed_robots(self, client, two_robots):
        ids = [r["id"] for r in two_robots]
        # Change settings first
        for rid in ids:
            client.put(
                f"/api/v1/robots/{rid}/settings",
                json={
                    "speed": 99.0,
                    "mode": "autonomous",
                    "language": "de-DE",
                    "volume": 1,
                    "brightness": 1,
                    "sleep_timeout": 1,
                    "wifi_enabled": False,
                },
            )
        res = client.post("/api/v1/settings/bulk/reset", json={"robot_ids": ids})
        assert res.status_code == 200
        body = res.json()
        assert body["updated_count"] == 2
        assert set(body["succeeded"]) == set(ids)

    def test_settings_are_actually_reset(self, client, two_robots):
        ids = [r["id"] for r in two_robots]
        for rid in ids:
            client.patch(f"/api/v1/robots/{rid}/settings", json={"volume": 1})
        client.post("/api/v1/settings/bulk/reset", json={"robot_ids": ids})
        for rid in ids:
            s = client.get(f"/api/v1/robots/{rid}/settings").json()
            assert s["volume"] == DEFAULT_SETTINGS["volume"]
            assert s["speed"] == DEFAULT_SETTINGS["speed"]

    def test_partial_success_unknown_id(self, client, created_robot):
        res = client.post(
            "/api/v1/settings/bulk/reset",
            json={"robot_ids": [created_robot["id"], "ghost-id"]},
        )
        assert res.status_code == 200
        body = res.json()
        assert body["updated_count"] == 1
        assert len(body["failed"]) == 1
        assert body["failed"][0]["robot_id"] == "ghost-id"

    def test_empty_robot_ids_returns_422(self, client):
        assert client.post("/api/v1/settings/bulk/reset", json={"robot_ids": []}).status_code == 422

    def test_all_unknown_returns_zero_updated(self, client):
        res = client.post("/api/v1/settings/bulk/reset", json={"robot_ids": ["x", "y"]})
        assert res.json()["updated_count"] == 0
