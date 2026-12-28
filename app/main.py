from fastapi import FastAPI

from app.api.exception_handlers import register_exception_handlers
from app.api.router import central_router
from app.core.config import Settings, settings
from app.core.lifespan import lifespan_manager
from app.core.logging import configure_logging


def create_app(conf: Settings) -> FastAPI:

    configure_logging(conf)

    app = FastAPI(
        title=conf.APP_NAME,
        description="A reusable, application-agnostic messaging backend.",
        version=conf.APP_VERSION,
        debug=conf.DEBUG,
        lifespan=lifespan_manager,
    )
    app.state.settings = conf
    register_exception_handlers(app)
    app.include_router(central_router)
    return app


app = create_app(settings)
