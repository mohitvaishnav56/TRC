from fastapi import APIRouter, Request, Response, status

from app.db.engine import check_database_readiness

health_router = APIRouter(tags=["System"])


@health_router.get("/health", status_code=status.HTTP_200_OK)
async def get_health(request: Request):
    conf = request.app.state.settings
    return {
        "status": "alive",
        "service": conf.APP_NAME,
        "version": conf.APP_VERSION,
    }


@health_router.get(
    "/ready",
    status_code=status.HTTP_200_OK,
    responses={
        status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "Service not ready"}
    },
)
async def get_readiness(request: Request, response: Response):
    conf = request.app.state.settings
    engine = request.app.state.engine
    db_connected = await check_database_readiness(engine)

    response_dict = {
        "status": "ready",
        "service": conf.APP_NAME,
        "version": conf.APP_VERSION,
        "dependencies": {},
    }

    if db_connected:
        response_dict["dependencies"]["database"] = "healthy"
    else:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        response_dict["dependencies"]["database"] = "unhealthy"
        response_dict["status"] = "not_ready"

    return response_dict
