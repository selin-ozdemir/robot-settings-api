from app.repositories.robot_repository import InMemoryRobotRepository
from app.repositories.settings_repository import InMemorySettingsRepository
from app.services.robot_service import RobotService
from app.services.settings_service import SettingsService

# Shared singletons — swap these implementations to add a real database
_robot_repo = InMemoryRobotRepository()
_settings_repo = InMemorySettingsRepository()
_robot_service = RobotService(_robot_repo, _settings_repo)
_settings_service = SettingsService(_robot_repo, _settings_repo)


def get_robot_service() -> RobotService:
    return _robot_service


def get_settings_service() -> SettingsService:
    return _settings_service
