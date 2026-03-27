from app.models.settings import RobotSettings
from app.repositories.base import AbstractSettingsRepository


class InMemorySettingsRepository(AbstractSettingsRepository):
    def __init__(self):
        self._store: dict[str, RobotSettings] = {}

    async def get(self, robot_id: str) -> RobotSettings | None:
        return self._store.get(robot_id)

    async def upsert(self, settings: RobotSettings) -> RobotSettings:
        self._store[settings.robot_id] = settings
        return settings

    async def delete(self, robot_id: str) -> bool:
        return self._store.pop(robot_id, None) is not None

    async def get_many(self, robot_ids: list[str]) -> list[RobotSettings]:
        return [self._store[rid] for rid in robot_ids if rid in self._store]
