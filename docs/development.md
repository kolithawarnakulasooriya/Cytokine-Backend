# Local development

This service uses standard CPython 3.14.10, a committed uv lock, and PostgreSQL 17.
Production version/hosting alignment remains a release gate. Commands run in
`Back-End/`; sibling projects remain read-only.

```bash
uv python install 3.14.10
uv sync --locked
python3 scripts/init_local_env.py
docker compose up -d --wait postgres
docker compose exec -T postgres createdb -U cytokine_local cytokine_test_harness
```

The generator refuses to overwrite `.env`, uses mode 0600 and independent random
keys, and prints no secret. Review the nonsecret origin/port settings locally if
needed. Compose binds only `127.0.0.1:55432` and uses its own named volume/project;
do not point these commands at a shared service. `createdb` is a one-time command;
an existing test harness database can be reused, with unique per-test databases
created and removed by the guarded test helper. The generated URL is deliberately
local; neither tests nor the application read the frontend's environment files.

```bash
uv run --locked pytest tests/unit
uv run --locked ruff check src tests migrations scripts/init_local_env.py
uv run --locked mypy
```

Run the implemented foundation service and complete local check set:

```bash
uv run --locked alembic upgrade head
uv run --locked uvicorn cytokine_backend.main:create_app --factory --host 127.0.0.1 --port 8000 --no-access-log
```

In a second terminal:

```bash
curl --fail http://127.0.0.1:8000/health/live
curl --fail http://127.0.0.1:8000/health/ready
uv run --locked pytest tests -m 'not live'
uv run --locked ruff format --check src tests migrations scripts/init_local_env.py
uv run --locked mypy
python3 scripts/check_contract_snapshot.py
python3 scripts/check_docs.py
uv run --locked pip-audit --local --skip-editable --progress-spinner off
```

Startup requires the exact reviewed migration head. Readiness becomes 503 on DB
unavailability/revision drift, while liveness remains process health. Import and
startup never migrate/create feature tables, seed users or call a provider.
Production rejects insecure cookies, test permission and a superuser/DB-creator
role. Provision a separate migration role and least-privileged runtime role before
deployment; local Compose's bootstrap role is development-only.

Only `/health/live` and `/health/ready` are registered. Unknown browser routes and
trailing slashes receive a safe JSON error; authentication/chats/worker remain
future tasks. No operator provisioning command is available yet. Signing keys
must be independent random values of at least 32 bytes and stay server-only.
The complete supported settings/defaults are in [.env.example](../.env.example)
and [config.py](../src/cytokine_backend/config.py); worker/stream/login bounds are
validated in advance, not a claim those features are implemented.

Pytest returns failure on no collected tests. External writes require separate
live authorization; no fixture is a production provider fallback.

Stop the isolated service with `docker compose down`. To delete only this
project's disposable database volume deliberately, use `docker compose down -v`.
Do not use volume removal against shared resources.
