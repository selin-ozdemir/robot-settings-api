"""Tests for rate limiting (429 responses when limits are exceeded)."""


def _exhaust(client, method, url, *, times, **kwargs):
    """Fire `times` requests and return all responses."""
    send = getattr(client, method)
    return [send(url, **kwargs) for _ in range(times)]


# ---------------------------------------------------------------------------
# Read endpoints — 60/minute
# ---------------------------------------------------------------------------

class TestReadRateLimit:
    def test_list_robots_allows_up_to_limit(self, client):
        responses = _exhaust(client, "get", "/api/v1/robots", times=60)
        assert all(r.status_code == 200 for r in responses)

    def test_list_robots_blocks_over_limit(self, client):
        _exhaust(client, "get", "/api/v1/robots", times=60)
        res = client.get("/api/v1/robots")
        assert res.status_code == 429

    def test_get_robot_blocks_over_limit(self, client, created_robot):
        rid = created_robot["id"]
        _exhaust(client, "get", f"/api/v1/robots/{rid}", times=60)
        assert client.get(f"/api/v1/robots/{rid}").status_code == 429

    def test_get_settings_blocks_over_limit(self, client, created_robot):
        rid = created_robot["id"]
        _exhaust(client, "get", f"/api/v1/robots/{rid}/settings", times=60)
        assert client.get(f"/api/v1/robots/{rid}/settings").status_code == 429


# ---------------------------------------------------------------------------
# Write endpoints — 30/minute
# ---------------------------------------------------------------------------

class TestWriteRateLimit:
    def test_create_robot_allows_up_to_limit(self, client):
        responses = _exhaust(
            client, "post", "/api/v1/robots",
            times=30, json={"name": "R", "model": "X"}
        )
        assert all(r.status_code == 201 for r in responses)

    def test_create_robot_blocks_over_limit(self, client):
        _exhaust(client, "post", "/api/v1/robots", times=30, json={"name": "R", "model": "X"})
        res = client.post("/api/v1/robots", json={"name": "R", "model": "X"})
        assert res.status_code == 429

    def test_patch_robot_blocks_over_limit(self, client, created_robot):
        rid = created_robot["id"]
        _exhaust(client, "patch", f"/api/v1/robots/{rid}", times=30, json={"name": "X"})
        assert client.patch(f"/api/v1/robots/{rid}", json={"name": "X"}).status_code == 429

    def test_replace_settings_blocks_over_limit(self, client, created_robot):
        rid = created_robot["id"]
        payload = {
            "speed": 50.0, "mode": "idle", "language": "en-US",
            "volume": 70, "brightness": 80, "sleep_timeout": 300, "wifi_enabled": True,
        }
        _exhaust(client, "put", f"/api/v1/robots/{rid}/settings", times=30, json=payload)
        assert client.put(f"/api/v1/robots/{rid}/settings", json=payload).status_code == 429

    def test_patch_settings_blocks_over_limit(self, client, created_robot):
        rid = created_robot["id"]
        _exhaust(client, "patch", f"/api/v1/robots/{rid}/settings", times=30, json={"speed": 10.0})
        assert client.patch(f"/api/v1/robots/{rid}/settings", json={"speed": 10.0}).status_code == 429

    def test_reset_settings_blocks_over_limit(self, client, created_robot):
        rid = created_robot["id"]
        _exhaust(client, "post", f"/api/v1/robots/{rid}/settings/reset", times=30)
        assert client.post(f"/api/v1/robots/{rid}/settings/reset").status_code == 429


# ---------------------------------------------------------------------------
# Bulk endpoints — 10/minute
# ---------------------------------------------------------------------------

class TestBulkRateLimit:
    def test_bulk_patch_allows_up_to_limit(self, client, created_robot):
        payload = {"robot_ids": [created_robot["id"]], "settings": {"speed": 10.0}}
        responses = _exhaust(client, "patch", "/api/v1/settings/bulk", times=10, json=payload)
        assert all(r.status_code == 200 for r in responses)

    def test_bulk_patch_blocks_over_limit(self, client, created_robot):
        payload = {"robot_ids": [created_robot["id"]], "settings": {"speed": 10.0}}
        _exhaust(client, "patch", "/api/v1/settings/bulk", times=10, json=payload)
        assert client.patch("/api/v1/settings/bulk", json=payload).status_code == 429

    def test_bulk_reset_allows_up_to_limit(self, client, created_robot):
        payload = {"robot_ids": [created_robot["id"]]}
        responses = _exhaust(client, "post", "/api/v1/settings/bulk/reset", times=10, json=payload)
        assert all(r.status_code == 200 for r in responses)

    def test_bulk_reset_blocks_over_limit(self, client, created_robot):
        payload = {"robot_ids": [created_robot["id"]]}
        _exhaust(client, "post", "/api/v1/settings/bulk/reset", times=10, json=payload)
        assert client.post("/api/v1/settings/bulk/reset", json=payload).status_code == 429

    def test_bulk_limit_is_stricter_than_write_limit(self, client, created_robot):
        # 11th bulk request should fail, whereas write limit allows 30
        payload = {"robot_ids": [created_robot["id"]], "settings": {"speed": 10.0}}
        _exhaust(client, "patch", "/api/v1/settings/bulk", times=10, json=payload)
        assert client.patch("/api/v1/settings/bulk", json=payload).status_code == 429
