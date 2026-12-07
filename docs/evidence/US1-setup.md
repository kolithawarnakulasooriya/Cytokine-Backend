# US1 repeatable service setup evidence

Date: 2026-12-06. Execution T020–T024/T026/T027; source B00.2/B00.3; frontend
working-template T01 prerequisite. Scope is the local foundation, not cloud or
authenticated conversation readiness. No Git repository/revision exists here.

Implemented validated server settings, pooled API lifespan, short database
transactions, migration revision checks, safe errors/no-store/request IDs, strict
DTOs, operational health routes and a pinned CI definition. Initial configuration
and readiness tests failed against the permissive scaffolds, then passed against
the implementation. The first combined red run had 120 failed/97 passed: 97
negative fixtures and 23 configuration/boundary/readiness failures.

Observed on standard CPython 3.14.10/macOS arm64, PostgreSQL 17.12 in the pinned
loopback container (see [foundation](foundation.md)):

| Check | Result |
| --- | --- |
| Clean temporary `uv sync --locked` and imports | Pass; graph and runtime fixed by `.python-version`/`uv.lock` |
| `uv run --locked ruff check src tests migrations scripts/init_local_env.py` | Pass |
| `uv run --locked ruff format --check src tests migrations scripts/init_local_env.py` | Pass |
| `uv run --locked mypy` | Strict pass, 54 source files at checkpoint |
| `uv run --locked pytest tests -m 'not live' -q` | 445 passed, no required skipped suite |
| `uv run --locked pytest tests --collect-only -q` | 445 collected |
| Empty required test directory | Exit 5 (earlier observed), not successful no-op |
| Missing/unsafe test DB URL/permission | Explicit guard failures; removing permission from the required PostgreSQL test produced exit 1 before any connection |
| New disposable DB → `upgrade base` → `upgrade head` | Pass; readiness false before foundation revision and true afterward |
| Current `0000_foundation` → same revision → `head` | Pass; idempotent forward migration at the only currently implemented revision |
| Missing revision at startup | Rejected without automatic schema creation |
| Revision changes after startup | `/health/ready` 503; `/health/live` stays 200 |
| Production role with superuser/create privileges | Startup rejected; HTTP client closed |
| Separate real Uvicorn process | Health 200, unfinished API JSON 404, slash 404, request-ID/no-store observed; SIGTERM shutdown, no forced SIGKILL |
| Unsafe production settings in subprocess | Process exits nonzero before serving |
| README migration/API startup against generated local `.env` | Pass; live/ready 200 and unknown API 404 observed over loopback HTTP |

The subprocess shutdown assertion was corrected to allow Uvicorn's documented-in-
source POSIX signal re-raise after lifespan shutdown (`0` or `-SIGTERM`), while
rejecting a helper timeout's forced SIGKILL. Resource closure is independently
asserted in lifespan HTTP tests. No worker cancellation/restart inference is drawn.

No later identity/business revision exists yet. Every currently available upgrade
boundary was exercised; later feature revisions require their own intermediate
upgrade tests. The foundation migration owns only the Alembic version boundary.

[CI workflow](../../.github/workflows/ci.yml) wires locked setup, generated ignored
credentials, isolated PostgreSQL, required unit/contract/HTTP/process checks,
lint/format/types, documentation/snapshot checks and advisory scan. Live writes are
excluded. YAML/pin/permission checks passed locally; **no remote CI run occurred**.
Checkout v6.1.0 and setup-uv v10.4.2 commit pins were verified through public
upstream tag objects and release pages:
[checkout](https://github.com/actions/checkout/releases/tag/v6.1.0),
[setup-uv](https://github.com/astral-sh/setup-uv/releases/tag/v10.4.2).
Composio discovery returned HTTP 401, so no authenticated GitHub operation ran.

Limits: production Linux runner, least-privileged deployment credentials, actual
model/endpoint/budget, accounts, worker, HTTPS edge and joint frontend remain
unobserved. The CI file and configuration defaults do not resolve these gates.

The manual API probe was stopped cleanly. The isolated loopback development PostgreSQL container remains available; teardown is documented in [development](../development.md). No external account or provider was provisioned.
