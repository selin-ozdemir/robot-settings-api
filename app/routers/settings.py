from fastapi import APIRouter, Depends, Request, status

from app.dependencies import get_settings_service
from app.limiter import limiter, READ_LIMIT, WRITE_LIMIT, BULK_LIMIT
from app.schemas.settings import (
    SettingsUpdate,
    SettingsPatch,
    SettingsResponse,
    BulkSettingsPatch,
    BulkResetRequest,
    BulkOperationResponse,
)
from app.services.settings_service import SettingsService

router = APIRouter(tags=["Settings"])


def _to_response(s) -> SettingsResponse:
    return SettingsResponse(
        robot_id=s.robot_id,
        speed=s.speed,
        mode=s.mode,
        language=s.language,
        volume=s.volume,
        brightness=s.brightness,
        sleep_timeout=s.sleep_timeout,
        wifi_enabled=s.wifi_enabled,
        updated_at=s.updated_at,
    )


# --- Per-robot settings ---

@router.get("/robots/{robot_id}/settings", response_model=SettingsResponse)
@limiter.limit(READ_LIMIT)
async def get_settings(
    request: Request,
    robot_id: str,
    service: SettingsService = Depends(get_settings_service),
):
    return _to_response(await service.get_settings(robot_id))


@router.put("/robots/{robot_id}/settings", response_model=SettingsResponse)
@limiter.limit(WRITE_LIMIT)
async def replace_settings(
    request: Request,
    robot_id: str,
    data: SettingsUpdate,
    service: SettingsService = Depends(get_settings_service),
):
    return _to_response(await service.replace_settings(robot_id, data))


@router.patch("/robots/{robot_id}/settings", response_model=SettingsResponse)
@limiter.limit(WRITE_LIMIT)
async def patch_settings(
    request: Request,
    robot_id: str,
    data: SettingsPatch,
    service: SettingsService = Depends(get_settings_service),
):
    return _to_response(await service.patch_settings(robot_id, data))


@router.post(
    "/robots/{robot_id}/settings/reset",
    response_model=SettingsResponse,
    status_code=status.HTTP_200_OK,
)
@limiter.limit(WRITE_LIMIT)
async def reset_settings(
    request: Request,
    robot_id: str,
    service: SettingsService = Depends(get_settings_service),
):
    return _to_response(await service.reset_settings(robot_id))


# --- Bulk operations ---

@router.patch("/settings/bulk", response_model=BulkOperationResponse)
@limiter.limit(BULK_LIMIT)
async def bulk_patch_settings(
    request: Request,
    data: BulkSettingsPatch,
    service: SettingsService = Depends(get_settings_service),
):
    return await service.bulk_patch(data)


@router.post("/settings/bulk/reset", response_model=BulkOperationResponse)
@limiter.limit(BULK_LIMIT)
async def bulk_reset_settings(
    request: Request,
    data: BulkResetRequest,
    service: SettingsService = Depends(get_settings_service),
):
    return await service.bulk_reset(data)
