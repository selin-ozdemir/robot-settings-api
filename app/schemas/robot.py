from datetime import datetime
from pydantic import BaseModel, Field


class RobotCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    model: str = Field(..., min_length=1, max_length=100)


class RobotUpdate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    model: str = Field(..., min_length=1, max_length=100)


class RobotPatch(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    model: str | None = Field(default=None, min_length=1, max_length=100)


class RobotResponse(BaseModel):
    id: str
    name: str
    model: str
    created_at: datetime
    updated_at: datetime


class RobotListResponse(BaseModel):
    total: int
    robots: list[RobotResponse]
