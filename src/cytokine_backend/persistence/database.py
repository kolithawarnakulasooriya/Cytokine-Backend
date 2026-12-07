"""Each operation owns a short transaction; no global/request-shared sessions."""

from collections.abc import AsyncIterator, Callable
from contextlib import AbstractAsyncContextManager, asynccontextmanager
from datetime import datetime
from types import TracebackType
from typing import Any, Protocol, Self

from sqlalchemy import MetaData, func, select, text
from sqlalchemy.engine import URL, make_url
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)


class SessionContext(Protocol):
    async def __aenter__(self) -> Self: ...
    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> bool | None: ...
    def begin(self) -> AbstractAsyncContextManager[Any]: ...


def database_url(value: str) -> URL:
    try:
        url = make_url(value)
        if (
            url.drivername != "postgresql+psycopg"
            or not url.host
            or not url.database
            or not url.username
            or not url.password
            or url.username in {"postgres", "root"}
        ):
            raise ValueError
        if any(key in url.query for key in ("host", "hostaddr", "dbname", "user", "password")):
            raise ValueError
        return url
    except Exception:
        raise ValueError(
            "A dedicated PostgreSQL psycopg URL with a non-root role is required"
        ) from None


def create_database_engine(
    url: str | URL,
    *,
    pool_size: int = 5,
    pool_timeout: float = 5,
    statement_timeout_ms: int = 5000,
    lock_timeout_ms: int = 1000,
) -> AsyncEngine:
    parsed = database_url(url) if isinstance(url, str) else url
    return create_async_engine(
        parsed,
        pool_size=pool_size,
        max_overflow=0,
        pool_timeout=pool_timeout,
        pool_pre_ping=True,
        hide_parameters=True,
        connect_args={
            "connect_timeout": 5,
            "options": (
                f"-c timezone=UTC -c statement_timeout={statement_timeout_ms} "
                f"-c lock_timeout={lock_timeout_ms} -c idle_in_transaction_session_timeout=10000"
            ),
        },
    )


def session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(engine, expire_on_commit=False, autoflush=False)


@asynccontextmanager
async def transaction[S: SessionContext](factory: Callable[[], S]) -> AsyncIterator[S]:
    async with factory() as session, session.begin():
        yield session


async def database_now(session: AsyncSession) -> datetime:
    # Wall time after lock waits, rather than PostgreSQL transaction-start now().
    value = await session.scalar(select(func.clock_timestamp()))
    if not isinstance(value, datetime) or value.tzinfo is None:
        raise RuntimeError("Database clock is unavailable")
    return value


async def revision_is_ready(engine: AsyncEngine, expected: str) -> bool:
    try:
        async with engine.connect() as connection:
            revisions = await connection.execute(text("SELECT version_num FROM alembic_version"))
            return list(revisions.scalars()) == [expected]
    except Exception:
        return False  # Readiness reports no URL, parameters or database exception details.
