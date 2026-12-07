# Proposed Operational Interfaces and Configuration

The API factory, explicit foundation migration and health routes are implemented locally. Worker/account/model operator commands below remain B01–B04 targets. [Quickstart](../quickstart.md) and [development](../../../docs/development.md) separate implemented and future commands. No deployment or account provisioning has occurred.

Implementation update, 2026-12-06: the API factory, explicit Alembic migration and health routes are now available. See [development](../../../docs/development.md) and [.env.example](../../../.env.example) for implemented commands/names. Worker and operator interfaces below remain targets; validated bounds do not imply feature enforcement.

## Process and operator interfaces

| Interface | Planned behavior |
| --- | --- |
| `uv run --locked uvicorn cytokine_backend.main:create_app --factory --host 127.0.0.1 --port 8000` | API process; validate settings, create pooled resources in lifespan, no automatic migration/provider fallback |
| `uv run --locked python -m cytokine_backend.worker.main` | Separate worker process, bounded claims/watchdogs/reconciliation and graceful shutdown |
| `uv run --locked python -m cytokine_backend.cli users create --username analyst --display-name Analyst` | Provisional local-account profile only; prompt securely for password, no default password or command argument secret |
| `uv run --locked python -m cytokine_backend.cli users deactivate --username analyst` | Operator-only account disabling and session invalidation |
| `uv run --locked python -m cytokine_backend.cli users revoke-sessions --username analyst` | Revoke current contexts using shared auth version/session state |
| `uv run --locked python -m cytokine_backend.cli models sync` | Read configured approved IDs/provider metadata; unknown discoveries remain unapproved; fail clearly on missing real configuration |
| `uv run --locked python -m cytokine_backend.cli models grant --username analyst --model-id <approved-id>` | Proposed explicit grant profile, operator-only; no public admin API |
| `uv run --locked python -m cytokine_backend.cli models revoke --username analyst --model-id <approved-id>` | Revoke future model use; historical answering IDs remain visible to their owner |
| `uv run --locked alembic upgrade head` | Explicit controlled migration against deliberately selected DB, outside API/worker startup |

The account-source decision remains unanswered; do not execute credential-specific provisioning under the guise of an approved directory/local choice. Reconcile selected CLI behavior with B00.1 before affected implementation.

Proposed operational HTTP routes: `/health/live` (200 process liveness) and `/health/ready` (200 when app/migration/required operational dependencies are ready; 503 otherwise). They are outside `/api/v1` and return no secrets, schema details, provider URLs, or transcript data. Provider unavailability should be reflected in catalog/run behavior rather than creating a restart loop for a healthy API. The worker reports its heartbeat/queue/lease health through internal diagnostics; no public work-execution route is exposed.

## Configuration contract

The root [.env.example](../../../.env.example) is an existing proposal. B00.2 implements settings and reconciles new names below; no application currently reads them. Server-only secrets are supplied through ignored local environment files/secret storage, never browser-prefixed variables or committed values.

| Setting / group | Planned default or validation |
| --- | --- |
| CYTOKINE_ENV | development/test/production; production rejects test providers and insecure cookie mode |
| CYTOKINE_DATABASE_URL | Required; independent Cytokine PostgreSQL DB, never upstream DB; redact URL credentials |
| CYTOKINE_TEST_DATABASE_URL | Proposed required disposable test DB for integration; explicitly reject production/shared targets and fail when absent |
| CYTOKINE_BIND_HOST / CYTOKINE_PORT | 127.0.0.1 / 8000 for local run; explicit deployment configuration |
| CYTOKINE_ALLOWED_ORIGINS | Exact application origin list; no wildcard credentialed CORS; configured trusted proxies only |
| CYTOKINE_ALLOW_INSECURE_LOCAL_COOKIE | Development loopback-only exception; false/rejected in production |
| CYTOKINE_SESSION_IDLE_SECONDS / CYTOKINE_SESSION_ABSOLUTE_SECONDS | 1800 / 28800 initial contract policy; test-only shortened clocks/settings cannot enter production |
| CYTOKINE_CSRF_SIGNING_KEY / CYTOKINE_CURSOR_SIGNING_KEY | Proposed separate server secrets/key identifiers; required before multi-replica session/cursor use, purpose-separated and never logged |
| CYTOKINE_RUN_DEADLINE_SECONDS | 120 including queue, immutable per acceptance |
| CYTOKINE_EVENT_HEARTBEAT_SECONDS | At most 15; access watchdog no slower; no idle renewal |
| CYTOKINE_EVENT_RETENTION_SECONDS / CYTOKINE_IDEMPOTENCY_RETENTION_SECONDS | At least 86400 after required reference time; active work remains protected |
| CYTOKINE_INFERENCE_BASE_URL / CYTOKINE_INFERENCE_API_KEY | Required real server route/auth when needed; allowlisted, redacted, never returned to browser |
| CYTOKINE_APPROVED_MODEL_IDS / CYTOKINE_DEFAULT_MODEL_ID | Exact approved actual IDs; a default must resolve to an available permitted item for each user |
| Model budget/tokenizer policy | Required verified per-model configuration before accepting turns; no guessed context/output counts |
| CYTOKINE_MAX_ACTIVE_RUNS_PER_USER | Proposed 2 in development; shared atomic admission across replicas |
| Worker lease/renew/poll | Proposed 30 seconds / 5 seconds / 1 second; validate renew faster than expiry |
| Subscriber lease/renew/send timeout | Proposed 30 seconds / 5 seconds / 5 seconds; independent access recheck at most 15 seconds |
| Stream quotas / batch size | Proposed 4 per user, 64 per API process; at most 100 events and 1 MiB encoded frames per batch; shared admission gate plus lease-backed per-user enforcement |
| Frame/output limits | Delta 64 KiB, assistant UTF-8 content 128 KiB, every encoded SSE frame ≤1 MiB including final full content |
| Login throttle policy | Proposed 5 failures/account and 20/network per 15 minutes; shared expiring buckets, Retry-After; review/tune before production |

Final environment variable names for grouped worker/stream/model policy settings are chosen and documented in B00.2/B02.1 before runtime adoption. Grouped values above are concrete design constraints, not claims that unspecified settings already exist.

## Startup, shutdown, migration, and release

Fail startup on unsafe required settings, absent signing secrets, DB incompatibility, or incomplete migrations. Do not silently create schema or load demonstration users. Model discovery outage may yield explicit unavailable catalog/generation state without exposing credentials or enabling fallback.

API shutdown detaches observers and closes clients/sessions without cancelling accepted work. Worker shutdown stops claims, attempts bounded completion, then invalidates/releases authority through the documented recovery path; crash tests still must cover ungraceful death. Resolve overdue or interrupted work using DB deadline/epoch, never by reusing an old in-memory task handle.

Use a controlled additive migration step, compatible API/worker artifact identities and previous supported client, staged validation, measured limits, backup/restore objectives, and rollback rehearsal before promotion. Production resources/owners/retention/capacity remain I01–I04 gates. A command existing, running successfully locally, or being documented does not authorize a live deployment.
