import pytest
from fastapi.testclient import TestClient
from app.repositories.robot_repository import InMemoryRobotRepository
from app.repositories.settings_repository import InMemorySettingsRepository
from app.services.robot_service import RobotService
from app.services.settings_service import SettingsService
import app.dependencies as deps
from app.limiter import limiter
from main import app


@pytest.fixture(autouse=True)
def reset_stores():
    """Replace shared singletons with fresh instances before every test."""
    robot_repo = InMemoryRobotRepository()
    settings_repo = InMemorySettingsRepository()
    robot_svc = RobotService(robot_repo, settings_repo)
    settings_svc = SettingsService(robot_repo, settings_repo)

    deps._robot_repo = robot_repo
    deps._settings_repo = settings_repo
    deps._robot_service = robot_svc
    deps._settings_service = settings_svc

    limiter._storage.reset()
    yield


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def created_robot(client):
    """Helper: create one robot and return its response JSON."""
    res = client.post("/api/v1/robots", json={"name": "Alpha", "model": "R2"})
    assert res.status_code == 201
    return res.json()


@pytest.fixture
def two_robots(client):
    """Helper: create two robots, return list of response JSONs."""
    r1 = client.post("/api/v1/robots", json={"name": "Alpha", "model": "R2"}).json()
    r2 = client.post("/api/v1/robots", json={"name": "Beta", "model": "X1"}).json()
    return [r1, r2]
