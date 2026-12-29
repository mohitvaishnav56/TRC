import logging
from asyncio import timeout
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db.engine import create_database_engine, verify_database_connection
from app.db.session import create_session_factory

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan_manager(app: FastAPI):
    logger.info("TRC application starting.")
    settings = app.state.settings
    engine = create_database_engine(settings)
    try:
        async with timeout(delay=15):
            await verify_database_connection(engine)
            logger.info("Database Connection Successfull")
            
        session_factory = create_session_factory(engine)
        app.state.session_factory = session_factory
        app.state.engine = engine
        yield
    finally:
        await engine.dispose()
        logger.info("TRC application shutting down.")
