from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class RobotNotFoundError(Exception):
    def __init__(self, robot_id: str):
        self.robot_id = robot_id
        super().__init__(f"Robot '{robot_id}' not found")


class SettingsNotFoundError(Exception):
    def __init__(self, robot_id: str):
        self.robot_id = robot_id
        super().__init__(f"Settings for robot '{robot_id}' not found")


def add_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(RobotNotFoundError)
    async def robot_not_found_handler(request: Request, exc: RobotNotFoundError):
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(SettingsNotFoundError)
    async def settings_not_found_handler(request: Request, exc: SettingsNotFoundError):
        return JSONResponse(status_code=404, content={"detail": str(exc)})
