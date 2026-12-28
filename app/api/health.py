from fastapi import APIRouter, Request, status

health_router = APIRouter(tags=["System"])


@health_router.get("/health", status_code=status.HTTP_200_OK)
async def get_health(request: Request):
    conf = request.app.state.settings
    return {
        "status": "alive",
        "service": conf.APP_NAME,
        "version": conf.APP_VERSION,
    }


@health_router.get("/ready", status_code=status.HTTP_200_OK)
async def get_readiness(request: Request):
    conf = request.app.state.settings
    return {
        "status": "ready",
        "service": conf.APP_NAME,
        "version": conf.APP_VERSION,
        "dependencies": {},
    }
