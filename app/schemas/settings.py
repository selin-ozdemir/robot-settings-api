from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field


class SettingsUpdate(BaseModel):
    speed: float = Field(..., ge=0.0, le=100.0, description="Speed percentage (0-100)")
    mode: Literal["autonomous", "manual", "idle"] = Field(...)
    language: str = Field(..., min_length=2, max_length=10, description="BCP-47 language code e.g. en-US")
    volume: int = Field(..., ge=0, le=100, description="Volume level (0-100)")
    brightness: int = Field(..., ge=0, le=100, description="Brightness level (0-100)")
    sleep_timeout: int = Field(..., ge=0, le=86400, description="Idle timeout in seconds (0-86400)")
    wifi_enabled: bool = Field(..., description="Whether Wi-Fi is enabled")


class SettingsPatch(BaseModel):
    speed: float | None = Field(default=None, ge=0.0, le=100.0)
    mode: Literal["autonomous", "manual", "idle"] | None = Field(default=None)
    language: str | None = Field(default=None, min_length=2, max_length=10)
    volume: int | None = Field(default=None, ge=0, le=100)
    brightness: int | None = Field(default=None, ge=0, le=100)
    sleep_timeout: int | None = Field(default=None, ge=0, le=86400)
    wifi_enabled: bool | None = Field(default=None)


class SettingsResponse(BaseModel):
    robot_id: str
    speed: float
    mode: str
    language: str
    volume: int
    brightness: int
    sleep_timeout: int
    wifi_enabled: bool
    updated_at: datetime


class BulkSettingsPatch(BaseModel):
    robot_ids: list[str] = Field(..., min_length=1, description="List of robot IDs to update")
    settings: SettingsPatch


class BulkResetRequest(BaseModel):
    robot_ids: list[str] = Field(..., min_length=1, description="List of robot IDs to reset")


class BulkFailure(BaseModel):
    robot_id: str
    reason: str


class BulkOperationResponse(BaseModel):
    succeeded: list[str]
    failed: list[BulkFailure]
    updated_count: int
