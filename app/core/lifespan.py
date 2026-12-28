import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan_manager(app: FastAPI):
    logger.info("TRC application starting.")
    try:
        yield
    finally:
        logger.info("TRC application shutting down.")
