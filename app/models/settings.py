from dataclasses import dataclass, field
from datetime import datetime, timezone


DEFAULT_SETTINGS: dict = {
    "speed": 50.0,
    "mode": "idle",
    "language": "en-US",
    "volume": 70,
    "brightness": 80,
    "sleep_timeout": 300,
    "wifi_enabled": True,
}


@dataclass
class RobotSettings:
    robot_id: str
    speed: float = DEFAULT_SETTINGS["speed"]
    mode: str = DEFAULT_SETTINGS["mode"]
    language: str = DEFAULT_SETTINGS["language"]
    volume: int = DEFAULT_SETTINGS["volume"]
    brightness: int = DEFAULT_SETTINGS["brightness"]
    sleep_timeout: int = DEFAULT_SETTINGS["sleep_timeout"]
    wifi_enabled: bool = DEFAULT_SETTINGS["wifi_enabled"]
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
