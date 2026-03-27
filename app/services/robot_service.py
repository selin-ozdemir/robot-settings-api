from datetime import datetime, timezone

from app.exceptions import RobotNotFoundError
from app.models.robot import Robot
from app.models.settings import RobotSettings, DEFAULT_SETTINGS
from app.repositories.base import AbstractRobotRepository, AbstractSettingsRepository
from app.schemas.robot import RobotCreate, RobotUpdate, RobotPatch


class RobotService:
    def __init__(
        self,
        robot_repo: AbstractRobotRepository,
        settings_repo: AbstractSettingsRepository,
    ):
        self._robots = robot_repo
        self._settings = settings_repo

    async def list_robots(self, skip: int, limit: int, name_filter: str | None):
        return await self._robots.list(skip, limit, name_filter)

    async def get_robot(self, robot_id: str) -> Robot:
        robot = await self._robots.get(robot_id)
        if not robot:
            raise RobotNotFoundError(robot_id)
        return robot

    async def create_robot(self, data: RobotCreate) -> Robot:
        robot = Robot(name=data.name, model=data.model)
        await self._robots.create(robot)
        # Auto-initialize default settings
        await self._settings.upsert(RobotSettings(robot_id=robot.id))
        return robot

    async def update_robot(self, robot_id: str, data: RobotUpdate) -> Robot:
        robot = await self.get_robot(robot_id)
        robot.name = data.name
        robot.model = data.model
        robot.updated_at = datetime.now(timezone.utc)
        return await self._robots.update(robot)

    async def patch_robot(self, robot_id: str, data: RobotPatch) -> Robot:
        robot = await self.get_robot(robot_id)
        if data.name is not None:
            robot.name = data.name
        if data.model is not None:
            robot.model = data.model
        robot.updated_at = datetime.now(timezone.utc)
        return await self._robots.update(robot)

    async def delete_robot(self, robot_id: str) -> None:
        robot = await self.get_robot(robot_id)
        await self._robots.delete(robot.id)
        await self._settings.delete(robot.id)
