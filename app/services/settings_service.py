from datetime import datetime, timezone

from app.exceptions import RobotNotFoundError, SettingsNotFoundError
from app.models.settings import RobotSettings, DEFAULT_SETTINGS
from app.repositories.base import AbstractRobotRepository, AbstractSettingsRepository
from app.schemas.settings import SettingsUpdate, SettingsPatch, BulkSettingsPatch, BulkResetRequest


class SettingsService:
    def __init__(
        self,
        robot_repo: AbstractRobotRepository,
        settings_repo: AbstractSettingsRepository,
    ):
        self._robots = robot_repo
        self._settings = settings_repo

    async def get_settings(self, robot_id: str) -> RobotSettings:
        if not await self._robots.get(robot_id):
            raise RobotNotFoundError(robot_id)
        settings = await self._settings.get(robot_id)
        if not settings:
            raise SettingsNotFoundError(robot_id)
        return settings

    async def replace_settings(self, robot_id: str, data: SettingsUpdate) -> RobotSettings:
        if not await self._robots.get(robot_id):
            raise RobotNotFoundError(robot_id)
        settings = RobotSettings(
            robot_id=robot_id,
            speed=data.speed,
            mode=data.mode,
            language=data.language,
            volume=data.volume,
            brightness=data.brightness,
            sleep_timeout=data.sleep_timeout,
            wifi_enabled=data.wifi_enabled,
            updated_at=datetime.now(timezone.utc),
        )
        return await self._settings.upsert(settings)

    async def patch_settings(self, robot_id: str, data: SettingsPatch) -> RobotSettings:
        settings = await self.get_settings(robot_id)
        if data.speed is not None:
            settings.speed = data.speed
        if data.mode is not None:
            settings.mode = data.mode
        if data.language is not None:
            settings.language = data.language
        if data.volume is not None:
            settings.volume = data.volume
        if data.brightness is not None:
            settings.brightness = data.brightness
        if data.sleep_timeout is not None:
            settings.sleep_timeout = data.sleep_timeout
        if data.wifi_enabled is not None:
            settings.wifi_enabled = data.wifi_enabled
        settings.updated_at = datetime.now(timezone.utc)
        return await self._settings.upsert(settings)

    async def reset_settings(self, robot_id: str) -> RobotSettings:
        if not await self._robots.get(robot_id):
            raise RobotNotFoundError(robot_id)
        settings = RobotSettings(robot_id=robot_id, updated_at=datetime.now(timezone.utc))
        return await self._settings.upsert(settings)

    async def bulk_patch(self, data: BulkSettingsPatch) -> dict:
        succeeded = []
        failed = []
        for robot_id in data.robot_ids:
            try:
                await self.patch_settings(robot_id, data.settings)
                succeeded.append(robot_id)
            except (RobotNotFoundError, SettingsNotFoundError) as e:
                failed.append({"robot_id": robot_id, "reason": str(e)})
        return {"succeeded": succeeded, "failed": failed, "updated_count": len(succeeded)}

    async def bulk_reset(self, data: BulkResetRequest) -> dict:
        succeeded = []
        failed = []
        for robot_id in data.robot_ids:
            try:
                await self.reset_settings(robot_id)
                succeeded.append(robot_id)
            except RobotNotFoundError as e:
                failed.append({"robot_id": robot_id, "reason": str(e)})
        return {"succeeded": succeeded, "failed": failed, "updated_count": len(succeeded)}
