# Cytokine Backend Agent Instructions

## Scope and current state

Build the Python application BFF for the sibling Cytokine frontend. The local health-only foundation is implemented; authenticated browser operations and worker remain pending. Start with [README](README.md), [foundation acceptance](docs/evidence/B00.md), [Architecture](Architecture.md), [tasks](docs/Tasks.md), [API contract](docs/API_CONTRACT.md), and [coding workflow](docs/CODEX_GUIDE.md). Use this canonical `AGENTS.md` filename for agent discovery.

The authorized project boundary is this `Back-End/` directory. Treat `../Front-End/` and `../../open-webui/` as read-only inputs unless the user authorizes changes there. The reference is a design/source reference; do not import `open_webui`, run its startup scripts, or copy its application wholesale. Source reuse requires recording provenance and applicable terms; see [reference analysis](docs/REFERENCE_ANALYSIS.md).

## Task selection and implementation

Select one ready unchecked task from [Tasks](docs/Tasks.md). Preserve frontend B00–B05/T00–T07 mappings and reviewer-owned release markers. Follow dependencies; B02 precedes chat sending. Record assumptions and unresolved external prerequisites in [integration decisions](docs/INTEGRATION_DECISIONS.md). Continue independent local work when a live dependency is unavailable.

Deliver small vertical increments with behavior, meaningful tests, and evidence. Do not mark a feature complete for a stub, fixture, design, skipped test, or simulated provider result. A documentation baseline is not a live backend. Do not invent a service owner, tenant model, provider alias, deployment, approval, or passing check.

## Architecture rules

- Public routes are the 14 operations under `/api/v1` in [the contract snapshot](contracts/frontend/openapi.yaml). Keep `snake_case`, nullable fields, wrappers, status codes, and the six event variants exact. Contract changes require the coordinated workflow in [contracts/README](contracts/README.md).
- Use thin FastAPI routers, application services that own transactions, explicit persistence repositories, and a provider adapter. Proposed paths are in Architecture; create them as tasks become ready.
- Use PostgreSQL for concurrency and durability acceptance, with SQLAlchemy async sessions and Alembic migrations. One async task owns one DB session. Never hold a transaction while awaiting provider output or a browser stream.
- Commit user message, assistant placeholder, run, idempotency response, and dispatch intent atomically before 202. One nonterminal run per chat is a database invariant.
- Persist an event, materialized content/status, and assistant watermark in one transaction before streaming it. Contiguous sequence numbers are per run. Browser disconnect detaches observation; only the cancellation route requests cancellation.
- Use leased work, fencing, deadlines, and reconciliation. An in-process task dictionary or FastAPI `BackgroundTasks` alone cannot own accepted work.

## Authentication and data handling

Use username/password and opaque server-side cookie sessions. No browser bearer token, JWT response, self-registration, or trusted browser-supplied owner/history/provider URL. Derive identity from the session and enforce ownership on every chat/message/run/event request. Foreign and missing resources return the same 404 shape.

Validate Origin and synchronizer CSRF on mutations, including login/logout. Production cookie: `__Host-cytokine_session`, HttpOnly, Secure, SameSite=Lax, Path=/, no Domain. The HTTP development exception is loopback-only and rejected in production. Redact passwords, cookies, CSRF values, provider keys, prompts, and transcripts from logs. Use `no-store` on private responses and the agreed safe error envelope, including validation errors.

## Coding conventions and checks

Use the small typed Python package, four-space indentation, `snake_case` modules/functions, `PascalCase` types, UTC-aware timestamps, and explicit timeouts. Prefer standard facilities and established libraries over custom authentication/crypto. Standard CPython 3.14.10 and the compatible dependency graph are pinned in `.python-version`/`uv.lock`; keep installation locked.

Available now:

```bash
python3 scripts/check_contract_snapshot.py
python3 scripts/check_docs.py
```

Application checks now available (see [development](docs/development.md)):

```bash
uv sync --locked
uv run --locked ruff check src tests migrations scripts/init_local_env.py
uv run --locked ruff format --check src tests migrations scripts/init_local_env.py
uv run --locked mypy
uv run --locked pytest tests -m 'not live'
```

Integration tests require the explicitly permitted disposable PostgreSQL target.
The suite covers foundation startup in a separate API process; worker restart,
browser features, actual inference and HTTPS suites remain future acceptance. See
[TESTING](docs/TESTING.md). Never report a prepared or skipped check as executed.

## Completion and handoff

Update task status with a redacted evidence link, checks actually run, limitations, and remaining dependencies. Use [task evidence](docs/templates/TASK_EVIDENCE.md) and [release evidence](docs/templates/RELEASE_EVIDENCE.md). PRs identify backend and frontend task IDs, resulting behavior, contract/migration effects, and verification. Do not manually edit copied contract files or generated frontend clients. Keep future RAG, tools, approvals, uploads, and chat management outside v0.1.
