from asyncio import timeout

from sqlalchemy import make_url, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from app.core.config import Settings


def create_database_engine(conf: Settings) -> AsyncEngine:
    parsed = make_url(conf.DATABASE_URL).set(drivername="postgresql+psycopg")
    engine = create_async_engine(parsed, pool_pre_ping=True, echo=False)
    return engine


async def verify_database_connection(engine: AsyncEngine) -> None:
    async with engine.connect() as connection:
        text_statement = text("SELECT 1")
        await connection.execute(statement=text_statement)


async def check_database_readiness(engine: AsyncEngine) -> bool:
    try:
        async with timeout(3):
            await verify_database_connection(engine)
            return True
    except SQLAlchemyError, TimeoutError:
        return False
