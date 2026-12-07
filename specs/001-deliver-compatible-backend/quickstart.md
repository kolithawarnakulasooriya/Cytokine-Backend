# Quickstart and Validation Guide

Implementation update, 2026-12-06: the foundation commands are now implemented in
[local development](../../docs/development.md) with [observed evidence](../../docs/evidence/B00.md).
The original staged plan below is historical where it describes unavailable foundation tooling;
auth/worker/live commands remain gated and unavailable.

Date: 2026-12-06. This is a **staged implementation runbook**, not evidence of a working backend. The repository currently has documentation/contract checks only. API/worker, package/lockfile, Compose, migrations, operator commands, and application tests below must be created by the mapped roadmap tasks before these stages can run.

Read [plan](plan.md), [data model](data-model.md), [contracts](contracts/README.md), and [operational interface targets](contracts/operations.md). Run commands from the backend root unless a frontend directory is explicitly named. Keep passwords/keys out of command arguments, history, screenshots, and evidence.

## 1. Runnable now: documentation and pinned-contract checks

Prerequisite: Python 3. No dependency installation, Docker daemon, credentials, or inference connection is needed.

```bash
cd /Users/kolithawarnakulasooriya/Projects/Cytokine/Back-End
python3 scripts/check_docs.py
python3 scripts/check_contract_snapshot.py
python3 scripts/check_contract_snapshot.py --source ../Front-End/contracts
```

Expected: documentation references and all 219 copied contract files validate; source comparison matches the frontend when that sibling is available. These checks do not validate HTTP, PostgreSQL transactions, or live services. The existing documentation checker does not scan this feature's spec directory; the feature-artifact link/coverage/bindings checks are recorded separately in [validation](validation.md).

## 2. M0: foundation and migration harness

Available only after B00.2/B00.3 implement the package, pinned compatible runtime/lock, `compose.yaml` with a disposable `postgres` service, Alembic configuration, test harness, and documented entrypoints.

Prerequisites: selected standard CPython 3.14 patch, uv, verified Docker/Compose daemon readiness or an explicitly configured disposable PostgreSQL instance. The design major candidate is PostgreSQL 17; match the selected production major in integration/release testing. A Docker executable alone is not daemon evidence.

```bash
uv sync --locked --all-groups
uv lock --check
cp .env.example .env
docker compose up -d postgres
uv run --locked alembic upgrade head
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy src
uv run --locked pytest tests/unit
uv run --locked pytest tests/contract
```

Before migration, populate ignored `.env` with the selected **local disposable** database URL, exact frontend origin, and server signing keys required by the implemented settings. B00.2 must reconcile new settings from operations.md into the environment example. No default database password, user password, or signing secret is supplied by this guide. Never reuse the upstream Open WebUI database.

Expected: locked installation works without lock mutation, safe startup fails on missing/unsafe settings, migrations upgrade from empty/previous milestones, and schema tests validate all 194 fixture verdicts including bodyless/literal-stream cases. Empty tests and absent required DB configuration fail. This stage does not require a production model or complete user journeys.

## 3. M1–M3: identity, approved models, saved history

Entry gate: resolve the unanswered account-source decision in B00.1. The commands below describe the **provisional local-account profile**; they are not authorization to replace an actual directory or evidence the user selected local credentials. Review username/model-grant policy before credential-specific implementation.

After B01/B02/B03 implement the interfaces, run API in one terminal:

```bash
uv run --locked uvicorn cytokine_backend.main:create_app --factory --host 127.0.0.1 --port 8000
```

In another terminal, operator provisioning for this local profile prompts securely for throwaway passwords:

```bash
uv run --locked python -m cytokine_backend.cli users create --username analyst --display-name Analyst
uv run --locked python -m cytokine_backend.cli users create --username reviewer --display-name Reviewer
uv run --locked python -m cytokine_backend.cli models sync
```

Configure the actual approved model IDs, server route/auth, and verified context/tokenizer/output policy before model sync/generation. Use the documented operator grant command for each throwaway user and an actual approved ID; no production ID is hard-coded here. Missing real configuration must report unavailability rather than use demo responses. Test-provider injection belongs to the isolated test harness.

Frontend real development mode, in the frontend's directory:

```bash
cd /Users/kolithawarnakulasooriya/Projects/Cytokine/Front-End
npm ci
CYTOKINE_BFF_ORIGIN=http://127.0.0.1:8000 npm run dev
```

Use the frontend's recorded Node/npm toolchain; this backend plan changes no frontend source. The actual browser origin must match allowed origins. Loopback HTTP session exception is permitted only in development. Do not use `dev:mock` to claim this backend passed.

Expected scenarios:

- Sign in with each user, restore on refresh, reject bad credentials and forged Origin/CSRF, verify idle/absolute expiry and revocation through the controlled auth suite. Local HTTP cookie evidence is separate from HTTPS acceptance.
- List permitted/unavailable/empty model cases; select exact IDs and persist model choice. Verify forbidden models cannot be submitted or leaked through metadata.
- Seed more than 30 owned chats and more than 50 messages using isolated test fixtures. Search literal title characters, paginate tied timestamps, load older messages, restart API, and reopen saved state.
- Retry lost creation acknowledgment with the same identity and compare the exact original result. Attempt every foreign read/model mutation under the second account.
- Before M4 is complete, turn submission remains unavailable; an intermediate history service cannot return fabricated 202 accepted work.

## 4. M4–M5: durable execution and observation

Available only after B04/B05 implement all acceptance, job, event, watchdog, and replay behavior. Start a **separate** worker terminal:

```bash
cd /Users/kolithawarnakulasooriya/Projects/Cytokine/Back-End
uv run --locked python -m cytokine_backend.worker.main
```

Configure `CYTOKINE_TEST_DATABASE_URL` to a disposable, explicitly permitted DB. The integration harness must verify target isolation before creating/resetting data. Use the proposed marker groups only after B00.3 registers/implements them; missing marker/test/configuration is failure, not a skip/pass.

```bash
uv run --locked pytest tests/integration
uv run --locked pytest tests/integration -m concurrency
uv run --locked pytest tests/integration -m process_fault
uv run --locked pytest tests/integration -m replay
```

Expected validation journeys, linked to the existing specification outcomes:

| Journey | Actions and required result |
| --- | --- |
| SC-003 retry safety | At least 20 sequential and 10 concurrent unchanged retries per creation/submission; one accepted effect and identical original acknowledgment, including after terminal completion |
| SC-002 privacy | Second user cannot read/mutate/Stop/observe the first user's resources; foreign and missing results indistinguishable |
| SC-005 crash positions | Kill API after acceptance; kill worker before/after start-marker commit, during saved output, and after terminal save; recover queued work or explicit failed partial state without regeneration |
| SC-005 authority | Two workers, duplicate delivery, paused obsolete worker past lease; stale epoch cannot commit; lock-wait crossing deadline rejects late completion |
| SC-009 Stop races | Stop queued/running/already-terminal; race completion/timeout; one terminal result, accurate partial/full content, released active chat |
| SC-008 deadline | Queue-inclusive 120 seconds, with no fresh allowance after restart; safe timeout reconciliation and preserved partial output |
| SC-006 replay | Navigate/refresh/drop stream, late subscribe, missing notification, past/live overlap, expired history; authoritative text exactly once without another generation |
| SC-006 retention | Cleanup during terminal paged replay; successful lease-protected replay loses no unread frames; exact expired/future/floor boundary behavior |
| SC-007 observer revocation | Revoke/expire a session during blocked send; observation closes within the bounded watchdog policy while generation continues |
| Frame/resource limits | Split multi-byte text/deltas, JSON escaping near final-frame cap, many idle/slow readers, expired replay leases; no pool exhaustion, leaked resources, or falsely completed truncated output |

Fault tests use disposable subprocesses/process handles created by the harness; never broad `killall`, arbitrary production restarts, or guessed PIDs. No provider/network work is automatically retried after the persisted start marker. A restarted running turn may fail intentionally even if the crash occurred before the external send; this is the documented conservative policy.

## 5. M6: actual-service frontend and HTTPS acceptance

Entry gates: authorized staging HTTPS origin/edge, actual inference/model/token policy, two provisioned throwaway accounts, explicit test-write authorization, and ready B00–B05 implementation. Configuration flags do not themselves grant permission. No live test or deployment is performed by this planning command.

Supply these environment names through approved local/CI secret handling without printing values: `CYTOKINE_LIVE_ORIGIN`, `CYTOKINE_LIVE_USERNAME`, `CYTOKINE_LIVE_PASSWORD`, `CYTOKINE_LIVE_SECOND_USERNAME`, `CYTOKINE_LIVE_SECOND_PASSWORD`, and `CYTOKINE_LIVE_ALLOW_TEST_WRITES=yes` only in the authorized test scope.

Existing frontend commands, from its directory:

```bash
npm run contracts:check
npm run contracts:check-generated
npm run contracts:compat
npm run test:live
npm run test:live:e2e
```

The live HTTP/browser commands already exist, but are limited smoke coverage. Pair them with the backend restart/race/retention suites; do not claim they cover those automatically. Expected: five capabilities work through the actual edge, secure HttpOnly/SameSite/host-cookie flags, no browser bearer storage, API-before-SPA routing, deep links, no-store responses, incremental unbuffered output, and unauthorized/expired observers denied.

Measure queue delay and first-token time separately from frontend rendering. Record context length/model/load and effective Stop behavior, including provider compute-cancellation limitations. Use the existing frontend T089/T090/T093 ownership workflow to record actual evidence; do not change its reviewer markers as a side effect.

## 6. Upgrade, rollback, and evidence

Use the controlled migration/release sequence in [the release guide](../../docs/Release.md). Capture immutable API/worker/frontend/lock/contract/model/migration/edge identities, actual owners, dependencies, and known limits. Rehearse additive upgrade, compatible rollback, backup restore against agreed recovery objectives, and post-change login/history/turn/Stop/replay/privacy smoke checks.

Use [task evidence](../../docs/templates/TASK_EVIDENCE.md) and [release evidence](../../docs/templates/RELEASE_EVIDENCE.md). Record commands actually executed, exact outcome/environment and remaining limitations. Documentation, schema verdicts, controlled providers, actual PostgreSQL, actual inference, and staging HTTPS are distinct evidence classes. Only an authorized reviewed rollout with successful smoke checks can establish issued v0.1.0.
