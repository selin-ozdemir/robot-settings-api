from fastapi import APIRouter, Depends, Query, Request, status

from app.dependencies import get_robot_service
from app.limiter import limiter, READ_LIMIT, WRITE_LIMIT
from app.schemas.robot import (
    RobotCreate,
    RobotUpdate,
    RobotPatch,
    RobotResponse,
    RobotListResponse,
)
from app.services.robot_service import RobotService

router = APIRouter(prefix="/robots", tags=["Robots"])


def _to_response(robot) -> RobotResponse:
    return RobotResponse(
        id=robot.id,
        name=robot.name,
        model=robot.model,
        created_at=robot.created_at,
        updated_at=robot.updated_at,
    )


@router.get("", response_model=RobotListResponse)
@limiter.limit(READ_LIMIT)
async def list_robots(
    request: Request,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    name: str | None = Query(default=None, description="Filter by name (case-insensitive partial match)"),
    service: RobotService = Depends(get_robot_service),
):
    robots, total = await service.list_robots(skip, limit, name)
    return RobotListResponse(total=total, robots=[_to_response(r) for r in robots])


@router.post("", response_model=RobotResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit(WRITE_LIMIT)
async def create_robot(
    request: Request,
    data: RobotCreate,
    service: RobotService = Depends(get_robot_service),
):
    robot = await service.create_robot(data)
    return _to_response(robot)


@router.get("/{robot_id}", response_model=RobotResponse)
@limiter.limit(READ_LIMIT)
async def get_robot(
    request: Request,
    robot_id: str,
    service: RobotService = Depends(get_robot_service),
):
    robot = await service.get_robot(robot_id)
    return _to_response(robot)


@router.put("/{robot_id}", response_model=RobotResponse)
@limiter.limit(WRITE_LIMIT)
async def update_robot(
    request: Request,
    robot_id: str,
    data: RobotUpdate,
    service: RobotService = Depends(get_robot_service),
):
    robot = await service.update_robot(robot_id, data)
    return _to_response(robot)


@router.patch("/{robot_id}", response_model=RobotResponse)
@limiter.limit(WRITE_LIMIT)
async def patch_robot(
    request: Request,
    robot_id: str,
    data: RobotPatch,
    service: RobotService = Depends(get_robot_service),
):
    robot = await service.patch_robot(robot_id, data)
    return _to_response(robot)


@router.delete("/{robot_id}", status_code=status.HTTP_204_NO_CONTENT)
@limiter.limit(WRITE_LIMIT)
async def delete_robot(
    request: Request,
    robot_id: str,
    service: RobotService = Depends(get_robot_service),
):
    await service.delete_robot(robot_id)
