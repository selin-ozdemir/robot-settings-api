from app.models.robot import Robot
from app.repositories.base import AbstractRobotRepository


class InMemoryRobotRepository(AbstractRobotRepository):
    def __init__(self):
        self._store: dict[str, Robot] = {}

    async def get(self, robot_id: str) -> Robot | None:
        return self._store.get(robot_id)

    async def list(self, skip: int, limit: int, name_filter: str | None) -> tuple[list[Robot], int]:
        robots = list(self._store.values())
        if name_filter:
            robots = [r for r in robots if name_filter.lower() in r.name.lower()]
        total = len(robots)
        return robots[skip : skip + limit], total

    async def create(self, robot: Robot) -> Robot:
        self._store[robot.id] = robot
        return robot

    async def update(self, robot: Robot) -> Robot:
        self._store[robot.id] = robot
        return robot

    async def delete(self, robot_id: str) -> bool:
        return self._store.pop(robot_id, None) is not None
