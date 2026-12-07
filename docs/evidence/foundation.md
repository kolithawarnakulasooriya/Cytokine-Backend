# Foundation implementation evidence

Date: 2026-12-06. Scope: execution T001–T018, source B00.1 audit and B00.2/B00.3
foundation portions; frontend B00 dependency, not a live frontend acceptance.
No Git revision exists in this directory. No sibling source was changed.

Implemented: pinned standard CPython, locked minimal package, package boundaries,
isolated PostgreSQL Compose service, generated ignored local credentials, registered
pytest markers, guarded test databases, short transaction ownership, safe HTTP
errors, content-free structured logging, explicit Alembic baseline, controlled
test-only provider fixture and bounded subprocess helpers.

Observed on macOS arm64 with standard CPython 3.14.10, uv 0.13.7, Docker 29.8.2:

| Command / check | Observed result |
| --- | --- |
| `uv lock`, `uv sync --locked` | 84 resolved entries; 83 installed distributions plus project build; lock fresh |
| Clean `uv sync --locked` in a Python-managed temporary virtualenv | Success; imports reported Python 3.14.10, FastAPI 0.165.2, SQLAlchemy 2.1.10, psycopg 3.3.9, HTTPX 0.29.0 |
| `uv run --locked pip-audit --local --skip-editable --progress-spinner off` | No known vulnerabilities; own editable project explicitly excluded, no vulnerability suppression |
| `docker compose up -d --wait postgres` | Isolated local service healthy; PostgreSQL 17.12 (Debian 17.12-1.pgdg13+1) |
| PostgreSQL image | `postgres:17@sha256:97fb53376be3e4fb1a8a61421daa69dcc3bf2fa39bda3259f5245f9a455af1a9` |
| Initial targeted transaction/error/redaction tests | Eight behavior assertion failures before implementation; no import-only failure |
| `uv run --locked pytest tests/unit tests/integration/test_database_guards.py -q` | 20 passed, including real PostgreSQL create/migrate/rollback/clock/connection-release and six unsafe-target cases |
| `uv run --locked ruff check src tests migrations scripts/init_local_env.py` | Pass |
| `uv run --locked mypy` | Strict check passed (38 source files at checkpoint) |
| `uv run --locked pytest tests/fixtures --collect-only -q` | Exit 5, no tests; empty suite cannot pass |
| `python3 scripts/check_contract_snapshot.py --source ../Front-End/contracts` | 219 files, 14 operations, six events, 194 cases, 18 scenario definitions match |

Package metadata was read directly from PyPI for the selected graph; guidance was
checked against [FastAPI versioning](https://fastapi.tiangolo.com/deployment/versions/),
[SQLAlchemy async](https://docs.sqlalchemy.org/en/21/orm/extensions/asyncio.html), and
[uv locking](https://docs.astral.sh/uv/concepts/projects/sync/). Metadata alone was
not used as compatibility evidence: installation, imports, typing and behavior ran.
Advisory results describe the scan date, not a permanent guarantee.

Tests create and drop only unique `cytokine_test_` databases after both URL and
explicit disposable permission checks. No shared database was reset. Generated
secrets were not printed or committed. The foundation revision creates only the
Alembic version boundary; future identity/business tables remain unimplemented.

Pending: T019–T028 service/DTO/contract harness and CI; T029 account source and
normalization, T048 grant review, T082 collision review, actual inference and
I01–I04 platform/live evidence. No human acknowledgment, account approval, worker
durability, Linux deployment, cloud readiness, or release is claimed.
