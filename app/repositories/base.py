from abc import ABC, abstractmethod
from app.models.robot import Robot
from app.models.settings import RobotSettings


class AbstractRobotRepository(ABC):
    @abstractmethod
    async def get(self, robot_id: str) -> Robot | None: ...

    @abstractmethod
    async def list(self, skip: int, limit: int, name_filter: str | None) -> tuple[list[Robot], int]: ...

    @abstractmethod
    async def create(self, robot: Robot) -> Robot: ...

    @abstractmethod
    async def update(self, robot: Robot) -> Robot: ...

    @abstractmethod
    async def delete(self, robot_id: str) -> bool: ...


class AbstractSettingsRepository(ABC):
    @abstractmethod
    async def get(self, robot_id: str) -> RobotSettings | None: ...

    @abstractmethod
    async def upsert(self, settings: RobotSettings) -> RobotSettings: ...

    @abstractmethod
    async def delete(self, robot_id: str) -> bool: ...

    @abstractmethod
    async def get_many(self, robot_ids: list[str]) -> list[RobotSettings]: ...
