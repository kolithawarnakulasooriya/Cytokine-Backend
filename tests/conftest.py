from collections.abc import Mapping

import pytest


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    # A selected required suite must not become a successful collection of skipped tests.
    if not config.option.markexpr:
        live = [item for item in items if item.get_closest_marker("live")]
        if live:
            raise pytest.UsageError(
                "Select external tests explicitly with -m live or -m 'not live'."
            )


@pytest.fixture
def isolated_environment(monkeypatch: pytest.MonkeyPatch) -> Mapping[str, str]:
    from tests.helpers.environment import environment

    values = environment()
    for key, value in values.items():
        monkeypatch.setenv(key, value)
    return values
