# Cytokine Backend

Python application backend for the Cytokine frontend. **Status: local foundation T001–T028 implemented, 2026-12-06.** The health-only API, locked Python tooling, isolated PostgreSQL, explicit migration, safe errors/logging, strict public DTOs, contract harness and CI definition are implemented. Browser operations, authentication, generation, worker and deployment remain pending. See [acceptance evidence](docs/evidence/B00.md).

The first target is the frontend's **v0.1.0**: cookie sign-in, owned chat history, model selection, durable text turns, and recoverable SSE output. The frontend's local demo is implemented; its live B00–B05 dependencies remain pending.

| Start here | Purpose |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Rules loaded by coding agents |
| [Architecture.md](Architecture.md) | Backend design, data ownership, durability, and module boundaries |
| [docs/Tasks.md](docs/Tasks.md) | Ordered implementation work tied to frontend tasks |
| [docs/Release.md](docs/Release.md) | Incremental delivery and joint v0.1.0 gates |
| [docs/API_CONTRACT.md](docs/API_CONTRACT.md) | Exact browser boundary and endpoint ownership |
| [docs/REFERENCE_ANALYSIS.md](docs/REFERENCE_ANALYSIS.md) | Open WebUI findings and adoption decisions |
| [docs/CODEX_GUIDE.md](docs/CODEX_GUIDE.md) | Agent implementation and handoff workflow |
| [docs/INTEGRATION_DECISIONS.md](docs/INTEGRATION_DECISIONS.md) | Decisions, assumptions, and live blockers |
| [docs/TESTING.md](docs/TESTING.md) | Behavioral verification and frontend integration |
| [contracts/README.md](contracts/README.md) | Pinned frontend contract and update process |

The frontend source is `../Front-End/`; the Open WebUI source is `../../open-webui/backend/`. Their inspected revisions are recorded in the reference analysis and contract lock. Sibling projects have not been modified. This backend directory was empty and was not a Git repository when inspected.

Set up from this directory (see [local development](docs/development.md)):

```bash
uv python install 3.14.10
uv sync --locked
python3 scripts/init_local_env.py
docker compose up -d --wait postgres
docker compose exec -T postgres createdb -U cytokine_local cytokine_test_harness
uv run --locked alembic upgrade head
uv run --locked pytest tests -m 'not live'
uv run --locked ruff check src tests migrations scripts/init_local_env.py
uv run --locked mypy
```

The environment generator refuses replacement and prints no credentials. The
database guard requires a loopback `cytokine_test_` URL plus
`CYTOKINE_TEST_ALLOW_DISPOSABLE=yes`; integration tests create/drop only unique
databases they own. No frontend `.env.local` is read. The account-source decision
remains open before T029 credential-specific work.

Documentation and contract integrity checks:

```bash
python3 scripts/check_contract_snapshot.py
python3 scripts/check_docs.py
```

Compare the snapshot with the local frontend when it is available:

```bash
python3 scripts/check_contract_snapshot.py --source ../Front-End/contracts
```

These standard-library checks verify documentation links, coverage references, contract integrity, and fixture inventory. They do not validate live HTTP behavior or replace JSON Schema conformance tests. The copied frontend contract remains `0.1.0-provisional.1`, with no fabricated acknowledgment.

Start the implemented service after migration:

```bash
uv run --locked uvicorn cytokine_backend.main:create_app --factory --host 127.0.0.1 --port 8000 --no-access-log
```

Only `/health/live` and `/health/ready` are available. The copied contract remains
provisional; static fixture checks do not establish live browser conformance or
human acknowledgment. The next task, T029, requires the unanswered account-source
decision: Cytokine-managed credentials or an existing company directory.

The [feature specification](specs/001-deliver-compatible-backend/spec.md),
[implementation plan](specs/001-deliver-compatible-backend/plan.md) and
[150-task execution checklist](specs/001-deliver-compatible-backend/tasks.md)
preserve frontend roadmap/release mappings. Requirements-quality checklists and
release approvals remain separate from implementation evidence.
