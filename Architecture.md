# Cytokine Backend Architecture

Status: proposed implementation baseline, 2026-12-05, with single-organization scope confirmed 2026-12-06. This document defines the backend to build; it does not describe a deployed service. The source review is in [REFERENCE_ANALYSIS](docs/REFERENCE_ANALYSIS.md), delivery order in [Tasks](docs/Tasks.md), and unresolved operational choices in [INTEGRATION_DECISIONS](docs/INTEGRATION_DECISIONS.md). The [feature plan](specs/001-deliver-compatible-backend/plan.md) refines transaction, worker, replay, and validation design without implementing the runtime.

Implementation update, 2026-12-06: the local health-only foundation T001–T028 is
implemented on standard CPython 3.14.10/PostgreSQL 17.12, with locked dependencies,
safe lifecycle/errors/logging, strict DTOs, explicit migrations and contract/CI
harnesses. See [foundation evidence](docs/evidence/B00.md). Components below that
own authenticated conversations, inference, durable jobs and streaming remain
design targets; account source gates the next phase. No deployed service exists.

## 1. Goal and compatibility boundary

Provide the application BFF required by the existing frontend's five v0.1 capabilities. Preserve its `0.1.0-provisional.1` browser contract: 14 routes, six run events, cookie/CSRF authentication, server-owned conversation state, and explicit restart/reconnect behavior. Use Open WebUI's FastAPI/router/model/provider separation as a reference while implementing the smaller Cytokine boundary.

This is a separate Python package, not a renamed Open WebUI deployment. Open WebUI's email/JWT sign-in, broad feature surface, raw completion routes, rich chat documents, and process-local generation task handles do not directly satisfy the frontend contract. Its existing session records and message tables are useful references; they are not assumed to implement Cytokine's atomic run/event/idempotency invariants.

The application backend owns sessions, access policy, models, chats, turns, and recovery. vLLM or an optional configured gateway supplies inference only. RAG, uploaded files, tool execution, approvals, orchestration graphs, signup, account recovery, sharing, and chat rename/delete are excluded from v0.1.

## 2. Components and deployment

```mermaid
flowchart LR
    UI[Existing Cytokine static frontend] -->|Same-origin HTTPS| EDGE[Edge: API before SPA fallback]
    EDGE -->|Static assets and deep links| STATIC[Frontend host]
    EDGE -->|/api/v1| API[FastAPI BFF]
    API --> DB[(PostgreSQL / proposed Cloud SQL)]
    WORKER[Separate single-turn worker] -->|Claim durable work and persist events| DB
    WORKER --> ADAPTER[Approved model adapter]
    ADAPTER --> LLM[Private vLLM or selected gateway]
    DB -. Committed event reads .-> API
    QUEUE[Optional Cloud Tasks transport] -. Stable run IDs only .-> WORKER
```

Start with one deployable Python codebase and two process roles: API and worker. PostgreSQL stores sessions, operational state, events, and durable work. A worker claims a job row transactionally; no broker is required for the local durable baseline. A later Cloud Tasks adapter can dispatch stable run IDs while retaining the same database claim/fencing rules. Selection of the managed transport is a platform decision, not a prerequisite to local correctness.

API/worker processes can restart independently. Multiple workers coordinate through database leases and constraints. The API observes persisted output and never ties generation lifetime to an SSE request. Health/readiness routes are operational endpoints outside the 14 browser operations; define them in B00.2 and keep them inaccessible to the SPA fallback.

Production uses one HTTPS origin. The edge routes `/api/*` before SPA routes, returns JSON errors for unknown API paths, allows unbuffered SSE and 15-second heartbeats, and serves the frontend's existing `200.html` fallback for valid client routes. Static hosting, infrastructure ownership, and actual private inference connectivity remain unconfirmed.

## 3. Technology baseline

| Area | Selected direction | Verification before runtime adoption |
| --- | --- | --- |
| Python | Target Python 3.14, latest compatible patch selected in B00.2 | Lock exact patch and verify library/platform support; reference package currently declares Python 3.11–3.12 |
| HTTP/schema | FastAPI, Pydantic, Uvicorn | Lock a compatible set; public DTOs implement copied schemas, not ORM objects |
| Persistence | PostgreSQL, SQLAlchemy async, psycopg, Alembic | Match local/test major to the actual production offering; test constraints on PostgreSQL |
| Inference HTTP | One pooled async client, initially HTTPX | Explicit connect/read/overall deadlines, cancellation, bounded buffers; avoid double retry policies |
| Passwords | Established Argon2id implementation | Benchmark configured hashing cost, offload CPU work, verify existing-account policy |
| Tooling | uv lockfile, Ruff, strict mypy, pytest/AnyIO, HTTPX test client, JSON Schema 2020-12 validator | Local foundation checks implemented; feature/live suites remain pending |
| Runtime queue | PostgreSQL durable job/outbox rows and worker leases | Restart/duplicate-delivery tests before adopting a managed transport |

Do not copy upstream dependency pins or its full/slim requirements. A text-chat BFF does not need its document parsers, vector database clients, media libraries, Socket.IO, LDAP, plugins, or model loaders. Record exact chosen versions and advisories during implementation rather than describing this design as a tested dependency graph.

The design uses a worker because accepted generation must outlive a request/process; FastAPI's [background-task guidance](https://fastapi.tiangolo.com/tutorial/background-tasks/) distinguishes small process-local work from separate worker execution. Keep one async DB session per task, following [SQLAlchemy's concurrency guidance](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html#using-asyncsession-with-concurrent-tasks). PostgreSQL supports [partial unique indexes](https://www.postgresql.org/docs/current/indexes-partial.html) for the nonterminal-run constraint. The [Python support table](https://www.python.org/downloads/) was checked on 2026-12-05; a Python target is not evidence of dependency compatibility.

## 4. Proposed package boundaries

Create these paths incrementally; the tree is a target, not existing application code.

```text
src/cytokine_backend/
  main.py                       # app factory, lifecycle, router wiring
  config.py                     # validated environment settings
  api/
    dependencies.py             # identity, owner scope, service wiring
    errors.py                   # safe error/validation translation
    middleware.py               # request ID, cache, origin, CSRF hooks
    routers/{auth,models,chats,runs}.py
    schemas/{auth,models,chats,runs,events,errors}.py
  domain/
    entities.py                 # internal state and identifiers
    run_state.py                # permitted transitions and terminal arbitration
    errors.py
  services/
    auth.py                     # credential/session lifecycle
    models.py                   # catalog policy
    chats.py                    # list/read/model-change transactions
    turns.py                    # atomic acceptance and idempotency
    events.py                   # ordered writes and replay reads
  persistence/
    database.py                 # engine and short-lived sessions
    tables.py                   # SQLAlchemy mappings and constraints
    repositories/               # explicit data operations, no HTTP/provider calls
  providers/
    base.py                     # catalog/context/stream/cancel interface
    openai_compatible.py        # allowlisted private inference adapter
  worker/
    main.py                     # process entrypoint and graceful shutdown
    dispatcher.py               # durable claim/lease/fencing
    execute_turn.py             # context, provider stream, event commits
    reconcile.py                # deadlines, expired leases, orphan recovery
  security/{passwords,sessions,csrf,rate_limits}.py
  cli.py                        # operator-only account provisioning
migrations/                     # Alembic; explicit release migration step
tests/{unit,contract,integration}/
docs/evidence/                  # redacted observed checks only
contracts/frontend/             # immutable reviewed frontend snapshot
```

Routers parse HTTP and return DTOs. Services own transaction boundaries and use repositories. The worker uses the same domain and event services without constructing fake HTTP requests. Provider code cannot grant user permissions or modify chat records directly. Do not build a generic orchestration framework for the first single-turn worker.

## 5. Data model and invariants

| Entity | Required internal state / constraints |
| --- | --- |
| User/credential | Opaque user ID, normalized unique username, display name, password hash, active flag; provisioning is operator-only |
| Session | Hash of opaque session secret, nullable user for anonymous context, protected CSRF material, created/last-activity/idle/absolute expiry, revoked time; no raw session cookie in logs |
| Model policy | Approved exact catalog ID, display metadata, availability, context/tokenizer policy, configured provider route, owner access rule; private route/keys never serialized |
| Chat | Owner ID, title, saved model ID, integer version, nullable active-run ID, UTC timestamps; owner/recent index |
| Message | Chat ID, unique per-chat sequence, role, content, status, client-message UUID for user, model/run/watermark for assistant, UTC timestamps |
| Run | Chat/assistant/model IDs, state, deadline, last event sequence, safe error, lease owner/epoch/expiry, timestamps |
| Idempotency record | Unique owner + operation/resource scope + key, canonical validated-body hash, original HTTP status and JSON response, expiry of at least 24 hours |
| Dispatch intent/job | Stable run ID, ready time, claim lease/epoch, attempt/status metadata; insert with the accepted turn; bounded retry/reconciliation |
| Run event | Unique `(run_id, seq)`, exact public event payload/type, created time; retained through active life and at least 24 hours after terminal state |
| Login throttle | Shared bounded counters keyed by normalized account and trusted client network identity, expiring windows; numeric limits fixed in B01.4 |

Use foreign keys and uniqueness constraints, including `(chat_id, sequence)`, `(chat_id, client_message_id)` for non-null user IDs, `(run_id, seq)`, and one assistant per run. A partial unique index on `runs(chat_id)` for `queued/running/cancelling` backs one active run per chat. Resolve the chat/active-run foreign-key cycle with nullable active-run assignment in the acceptance transaction; do not rely on an in-memory lock.

Lock the chat row for turn acceptance, model changes, and terminal updates. Lock the run for event sequence allocation and state transitions. Adopt one consistent chat-then-run lock order for transactions requiring both. Never hold locks during provider I/O. Keep `active_run_id`, run state, assistant status, and chat version consistent within terminal commits.

Per-chat message sequences advance only on accepted messages. Chat versions start at 1 and advance on accepted turn/model mutations and terminal run updates, not each token. Run event sequences start at 1 with placeholder watermark 0. Render UTC-aware datetimes as the contract's ISO 8601 UTC strings. Internal owner/session/lease fields do not belong in public DTOs.

Use keyset history ordering `updated_at DESC, id DESC`, owner-scoped opaque cursors bound to title query, limit 30/max 100. Message pages default to the latest 50/max 100, ascending within a page, with an opaque older-page cursor. Escape substring patterns so title search treats `%` and `_` as text. Changing recent ordering can move rows between pages; the frontend already deduplicates/refetches.

## 6. Sessions and authorization

Bootstrap an anonymous context with `GET /auth/csrf`. Login validates trusted Origin, JSON, context-bound CSRF, and provisioned username/password; revoke the old context and rotate session/CSRF on success. `/auth/session` returns identity, CSRF token, and effective expiries. Logout revokes storage and expires the matching cookie; absent/expired context can return 204 after Origin validation, while a valid context requires its CSRF.

Production uses `__Host-cytokine_session` with HttpOnly, Secure, SameSite=Lax, Path=/ and no Domain. HTTP loopback development uses `cytokine_session`; production startup rejects the exception. Session policy is 30-minute idle and eight-hour absolute expiry. Successful authenticated chat creation, model change, turn submission, and cancellation renew idle expiry within the absolute bound. Reads, `/auth/session`, CSRF probes, status polling, and SSE heartbeats do not renew it; this matches the implemented frontend mock policy.

Same-origin hosting does not require browser cross-origin API access. Reject wildcard origins with credentials; any explicitly enabled development CORS policy must use exact trusted origins and retain CSRF enforcement. Only trust forwarded network/origin headers from configured proxies.

Username whitespace is trimmed. Proposed normalization is Unicode NFC plus casefold with normalized uniqueness; B00.1 must confirm directory compatibility before provisioning. Passwords are preserved exactly. Missing-account and wrong-password results share a safe generic response; use dummy hash verification and shared rate limiting. Do not enable public signup or accept identity in browser request fields.

Every resource lookup is constrained to authenticated owner scope, including cancel and stream replay. Unauthorized models return `MODEL_FORBIDDEN`; unavailable approved models return `MODEL_UNAVAILABLE`. Missing/foreign chats and runs use the same 404. The user confirmed that v0.1 serves one organization with private per-user conversations; organization membership grants no access to another user's work. Multiple-organization access and tenant selection are outside v0.1. Account credential source remains a separate unanswered decision.

## 7. Acceptance, idempotency, and dispatch

1. Validate session, Origin/CSRF, allowed JSON fields, size bounds, and owner scope. Begin a short transaction and reserve/look up the scoped idempotency key.
2. If an existing completed record has the same body hash, return its original status/body before checking the now-current chat version or active run. A changed body produces `IDEMPOTENCY_CONFLICT`. Serialize concurrent reservations with a database unique constraint and bounded lock/retry behavior.
3. For a new turn, lock the chat, check expected version, active run, saved/exact authorized model, and server-side token budget. Assemble context only from authorized stored history and server policy. Reject whitespace-only text, over 32,000 characters, or context overflow. Preserve accepted text exactly; never silently truncate history.
4. Atomically insert the complete user message, pending assistant placeholder/watermark 0, queued run/deadline, and durable job. Set active-run ID, update deterministic first-message title (at most 80 characters), increment chat version, and save the original 202 response in the idempotency record.
5. Return 202 only after commit. A lost response retries the unchanged request/key; it must not append a second pair of messages. Chat creation separately uses the same scoped replay approach with 201.

Use a unique user-message ID constraint as a second duplicate guard; the behavior for reusing `client_message_id` with a different key must be resolved in B00.1, since the provisional contract does not fully specify it. Do not invent a new public error code without coordinated contract review.

The worker claims committed jobs with short transactions and a renewable lease. Lease epochs fence stale workers: every event/terminal write verifies current ownership and epoch. Expired workers cannot commit after a new claim. At-least-once dispatch is expected; terminal or currently leased runs are safe no-ops on duplicate delivery.

Do not claim exactly-once external inference: a provider call may start before a worker crash is observed. In v0.1, a run that was already running when its lease is lost becomes a durable failure preserving partial output; it is not automatically regenerated or appended by a replacement attempt. Queued work can be claimed again safely. Settle the public failure code from the contract vocabulary in B04.1. Future resumable providers require an explicit adapter capability and decision.

## 8. Execution, terminal states, and cancellation

```mermaid
stateDiagram-v2
    [*] --> queued
    queued --> running
    queued --> cancelling
    running --> cancelling
    queued --> failed
    running --> failed
    running --> completed
    cancelling --> cancelled
    cancelling --> completed: completion already won
    cancelling --> failed
    completed --> [*]
    failed --> [*]
    cancelled --> [*]
```

The initial 120-second deadline runs from acceptance, including queue time. Reconciliation closes overdue queued/running/cancelling runs with durable `RUN_TIMEOUT`; it also releases the chat's active-run slot. Worker reads/persists cancellation intent, closes its provider stream, and commits `cancelled` unless another terminal outcome won. Completion, cancellation, timeout, and worker failure use a single locked terminal arbitration path. Exactly one terminal event/state wins.

Completion persists full content and `message.completed`, then `run.completed`; those two ordered events may share one transaction. Failed/cancelled runs persist partial text and matching assistant status with their terminal event. Clear active-run ID and increment chat version in the terminal transaction. Repeated cancel returns 202 with the current run, including an unchanged terminal result; closing a browser socket never changes run state.

Provider health is separate from access policy. The adapter sends exact served IDs, server-built history, bounded output budget, and streaming requests to an allowlisted URL. It translates provider deltas and errors; browser events never expose raw provider frames or `[DONE]`. Verify actual discovery, tokenizer/context rules, stream failure, and provider cancellation behavior in B02.3. If closing the upstream stream cannot stop compute, document that limitation while still preventing late commits to a terminal run.

## 9. Event log and SSE recovery

Public events are `run.started`, `message.delta`, `message.completed`, `run.completed`, `run.failed`, and `run.cancelled`. Event `seq`, SSE `id`, and envelope `seq` agree; `event` equals payload `type`. Sequences are contiguous per run. Write event, run state/sequence, assistant content/status/watermark together before publication. Every event, including non-text and terminal events, advances the assistant watermark.

Read events from PostgreSQL after the requested sequence and poll/wake for subsequent committed rows. A notification can reduce latency but is only a hint; the durable log remains authoritative. Reading repeatedly with `seq > last_sent` avoids a replay/live subscription gap without a separate pub/sub correctness dependency. Use bounded batches, release DB sessions before yielding bytes, and disconnect slow readers without cancelling generation.

Validate `after`/`Last-Event-ID` before stream headers. They must agree when both are supplied. Negative, malformed, or future cursors produce 400 `INVALID_EVENT_CURSOR`. Keep an event-retention floor per run; deleting prefixes is allowed only after terminal retention expires. A cursor behind that floor yields 410 `EVENTS_EXPIRED`, after ownership checks. Preserve final run/message snapshots independently of replay cleanup.

Revalidate session/revocation and current resource authorization at least every 15 seconds, send heartbeat comments without extending idle expiry, and close unauthorized subscribers. Use JSON errors before headers; generation failures after headers are durable `run.failed` events. Terminal streams replay remaining rows and close. EOF alone never proves completion.

Hydration reads content and its watermark from one message snapshot; the frontend then subscribes after that watermark. A separately fetched run may be newer and must not replace the message watermark. The frontend already deduplicates, reconnects, and polls status; the backend supplies persisted authoritative data without issuing another generation.

## 10. Operations and evolution

Record request/run IDs, status, model ID, queue wait, time to first token, provider duration, cancellation time, reconciliation counts, and replay lag without recording prompts or tokens. Track oldest queued job, expired leases, stuck nonterminal runs, DB pool usage, and terminal outcome conflicts. Shared throttling and per-user active-run/concurrency limits must work across API replicas; numeric capacities are measured and fixed before release.

Run migrations as a controlled release step rather than an uncoordinated side effect of every worker import. Use additive migrations and compatible API/worker rollouts. Staging must demonstrate database persistence, process death, event replay, cookie behavior, edge streaming, and rollback. See [Release](docs/Release.md).

Future F01–F05/R01–R05 work reuses stable IDs, authorization, run state, and event persistence. It adds explicit new schemas and decisions for retrieval, evidence provenance, tools, and approvals; those capabilities are not prerequisites for initial chat. [ADR 0001](docs/adr/0001-backend-foundation.md) records the initial tradeoffs.
