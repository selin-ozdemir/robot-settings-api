"""Tests for /api/v1/robots endpoints."""
import pytest


# ---------------------------------------------------------------------------
# POST /robots
# ---------------------------------------------------------------------------

class TestCreateRobot:
    def test_creates_robot_with_correct_fields(self, client):
        res = client.post("/api/v1/robots", json={"name": "Alpha", "model": "R2"})
        assert res.status_code == 201
        body = res.json()
        assert body["name"] == "Alpha"
        assert body["model"] == "R2"
        assert "id" in body
        assert "created_at" in body
        assert "updated_at" in body

    def test_missing_name_returns_422(self, client):
        res = client.post("/api/v1/robots", json={"model": "R2"})
        assert res.status_code == 422

    def test_missing_model_returns_422(self, client):
        res = client.post("/api/v1/robots", json={"name": "Alpha"})
        assert res.status_code == 422

    def test_empty_name_returns_422(self, client):
        res = client.post("/api/v1/robots", json={"name": "", "model": "R2"})
        assert res.status_code == 422

    def test_initializes_default_settings(self, client):
        robot = client.post("/api/v1/robots", json={"name": "Alpha", "model": "R2"}).json()
        settings = client.get(f"/api/v1/robots/{robot['id']}/settings").json()
        assert settings["speed"] == 50.0
        assert settings["mode"] == "idle"
        assert settings["volume"] == 70


# ---------------------------------------------------------------------------
# GET /robots
# ---------------------------------------------------------------------------

class TestListRobots:
    def test_empty_list(self, client):
        res = client.get("/api/v1/robots")
        assert res.status_code == 200
        assert res.json() == {"total": 0, "robots": []}

    def test_lists_all_robots(self, client, two_robots):
        res = client.get("/api/v1/robots")
        assert res.status_code == 200
        body = res.json()
        assert body["total"] == 2
        assert len(body["robots"]) == 2

    def test_name_filter(self, client, two_robots):
        res = client.get("/api/v1/robots?name=Alpha")
        body = res.json()
        assert body["total"] == 1
        assert body["robots"][0]["name"] == "Alpha"

    def test_name_filter_case_insensitive(self, client, two_robots):
        res = client.get("/api/v1/robots?name=alpha")
        assert res.json()["total"] == 1

    def test_pagination_skip(self, client, two_robots):
        res = client.get("/api/v1/robots?skip=1&limit=10")
        assert len(res.json()["robots"]) == 1

    def test_pagination_limit(self, client, two_robots):
        res = client.get("/api/v1/robots?skip=0&limit=1")
        body = res.json()
        assert len(body["robots"]) == 1
        assert body["total"] == 2  # total reflects unsliced count

    def test_invalid_skip_returns_422(self, client):
        assert client.get("/api/v1/robots?skip=-1").status_code == 422

    def test_limit_exceeds_max_returns_422(self, client):
        assert client.get("/api/v1/robots?limit=200").status_code == 422


# ---------------------------------------------------------------------------
# GET /robots/{id}
# ---------------------------------------------------------------------------

class TestGetRobot:
    def test_returns_correct_robot(self, client, created_robot):
        res = client.get(f"/api/v1/robots/{created_robot['id']}")
        assert res.status_code == 200
        assert res.json()["id"] == created_robot["id"]

    def test_unknown_id_returns_404(self, client):
        assert client.get("/api/v1/robots/does-not-exist").status_code == 404


# ---------------------------------------------------------------------------
# PUT /robots/{id}
# ---------------------------------------------------------------------------

class TestUpdateRobot:
    def test_full_update(self, client, created_robot):
        res = client.put(
            f"/api/v1/robots/{created_robot['id']}",
            json={"name": "New Name", "model": "X9"},
        )
        assert res.status_code == 200
        body = res.json()
        assert body["name"] == "New Name"
        assert body["model"] == "X9"

    def test_update_unknown_robot_returns_404(self, client):
        res = client.put("/api/v1/robots/no-such-id", json={"name": "X", "model": "Y"})
        assert res.status_code == 404

    def test_partial_body_returns_422(self, client, created_robot):
        res = client.put(f"/api/v1/robots/{created_robot['id']}", json={"name": "X"})
        assert res.status_code == 422


# ---------------------------------------------------------------------------
# PATCH /robots/{id}
# ---------------------------------------------------------------------------

class TestPatchRobot:
    def test_patch_name_only(self, client, created_robot):
        res = client.patch(
            f"/api/v1/robots/{created_robot['id']}", json={"name": "Patched"}
        )
        assert res.status_code == 200
        assert res.json()["name"] == "Patched"
        assert res.json()["model"] == created_robot["model"]  # unchanged

    def test_patch_model_only(self, client, created_robot):
        res = client.patch(
            f"/api/v1/robots/{created_robot['id']}", json={"model": "Z99"}
        )
        assert res.status_code == 200
        assert res.json()["model"] == "Z99"
        assert res.json()["name"] == created_robot["name"]

    def test_patch_unknown_robot_returns_404(self, client):
        assert client.patch("/api/v1/robots/no-id", json={"name": "X"}).status_code == 404


# ---------------------------------------------------------------------------
# DELETE /robots/{id}
# ---------------------------------------------------------------------------

class TestDeleteRobot:
    def test_delete_returns_204(self, client, created_robot):
        res = client.delete(f"/api/v1/robots/{created_robot['id']}")
        assert res.status_code == 204

    def test_robot_gone_after_delete(self, client, created_robot):
        client.delete(f"/api/v1/robots/{created_robot['id']}")
        assert client.get(f"/api/v1/robots/{created_robot['id']}").status_code == 404

    def test_settings_gone_after_delete(self, client, created_robot):
        rid = created_robot["id"]
        client.delete(f"/api/v1/robots/{rid}")
        assert client.get(f"/api/v1/robots/{rid}/settings").status_code == 404

    def test_delete_unknown_robot_returns_404(self, client):
        assert client.delete("/api/v1/robots/no-such-id").status_code == 404
