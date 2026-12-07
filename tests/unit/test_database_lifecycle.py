from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass, field

import anyio
import anyio.lowlevel
import pytest

from cytokine_backend.persistence.database import transaction


@dataclass
class Session:
    opened: bool = False
    closed: bool = False
    committed: bool = False
    rolled_back: bool = False
    connected: bool = False

    async def __aenter__(self) -> Session:
        self.opened = True
        return self

    async def __aexit__(self, *args: object) -> None:
        self.closed = True
        self.connected = False

    @asynccontextmanager
    async def begin(self) -> AsyncIterator[None]:
        self.connected = True
        try:
            yield
        except BaseException:
            self.rolled_back = True
            raise
        else:
            self.committed = True
        finally:
            self.connected = False


@dataclass
class Factory:
    sessions: list[Session] = field(default_factory=list)

    def __call__(self) -> Session:
        session = Session()
        self.sessions.append(session)
        return session


@pytest.mark.anyio
async def test_concurrent_tasks_own_distinct_sessions_and_release_before_external_wait() -> None:
    factory = Factory()
    inside, release = anyio.Event(), anyio.Event()

    async def operation() -> None:
        async with transaction(factory) as session:
            assert session.opened and session.connected
            inside.set()
            await release.wait()
        assert session.closed and not session.connected
        await anyio.lowlevel.checkpoint()  # A provider wait occurs after releasing the transaction.

    async with anyio.create_task_group() as group:
        group.start_soon(operation)
        await inside.wait()
        group.start_soon(operation)
        await anyio.lowlevel.checkpoint()
        release.set()
    assert len(factory.sessions) == 2
    assert factory.sessions[0] is not factory.sessions[1]
    assert all(session.committed and session.closed for session in factory.sessions)


@pytest.mark.anyio
async def test_failure_rolls_back_closes_and_does_not_swallow_error() -> None:
    factory = Factory()
    with pytest.raises(ValueError, match="operation failed"):
        async with transaction(factory):
            raise ValueError("operation failed")
    assert factory.sessions[0].rolled_back
    assert factory.sessions[0].closed
    assert not factory.sessions[0].committed


@pytest.mark.anyio
async def test_cancellation_releases_transaction() -> None:
    factory = Factory()
    with anyio.CancelScope() as scope:
        async with transaction(factory):
            scope.cancel()
            await anyio.lowlevel.checkpoint()
    assert factory.sessions[0].rolled_back and factory.sessions[0].closed
