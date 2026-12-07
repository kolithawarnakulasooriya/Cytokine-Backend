<!--
Sync Impact Report — temporary amendment review material; remove before committing.
Version change: unversioned scaffold → 1.0.0 (initial project constitution).
Modified principles:
- Principle 1 scaffold → I. Frontend Contract Compatibility
- Principle 2 scaffold → II. Server-Owned Identity and Private Data
- Principle 3 scaffold → III. Atomic Acceptance and Durable Execution
- Principle 4 scaffold → IV. Committed Events and Recoverable Observation
- Principle 5 scaffold → V. Evidence Before Completion
Added sections: project-specific Core Principles; Architecture and Scope Constraints;
Delivery Workflow and Release Gates; Governance rules.
Removed sections: none; generic examples replaced with project rules.
Follow-up TODOs: none. Unresolved live prerequisites remain tracked in
docs/INTEGRATION_DECISIONS.md; adoption does not resolve them or approve a release.
Dependent templates and commands: unchanged; they read this constitution at runtime.
-->
# Cytokine Backend Constitution

## Core Principles

### I. Frontend Contract Compatibility

The backend MUST implement the existing Cytokine frontend's application BFF boundary.
The browser API MUST preserve the 14 operations under `/api/v1` in the pinned
[OpenAPI snapshot](../../contracts/frontend/openapi.yaml), currently
`0.1.0-provisional.1`, and the semantics in the
[API contract](../../docs/API_CONTRACT.md). Public DTOs MUST preserve `snake_case`,
required and nullable fields, response wrappers, status codes, safe error envelopes,
and the six defined run event variants. Run status and cancellation MUST return
`{run}` wrappers. Validation errors MUST use the agreed error envelope.

The server MUST derive conversation context from authorized stored history and server
policy. It MUST reject writable owner, history, system-policy, and provider-URL fields
outside the request schemas. Model selection MUST use exact authorized catalog IDs;
access and availability MUST remain distinct. Context overflow MUST fail explicitly
without silently dropping history or changing accepted user text.

Contract changes MUST follow the coordinated
[snapshot workflow](../../contracts/README.md), including affected schemas, examples,
scenarios, generated clients, consumers, compatibility review, and observed behavioral
checks. Copied contract files and generated clients MUST NOT be edited by hand or
weakened to accommodate an implementation. A provisional snapshot or passing check
MUST NOT be represented as joint contract approval.

Rationale: the frontend already consumes this boundary; its compatibility depends on
both wire shapes and stateful behavior.

### II. Server-Owned Identity and Private Data

Authentication MUST use provisioned username/password accounts and opaque server-side
cookie sessions. The backend MUST NOT expose browser bearer tokens, JWT responses, or
public self-registration. Passwords MUST remain unchanged during verification and MUST
use an established password-hashing implementation. Login MUST rotate session and
synchronizer CSRF context; logout MUST revoke the stored session. Missing-account and
wrong-password responses MUST remain indistinguishable and use shared throttling.

Every chat, message, run, cancellation, and event lookup MUST enforce ownership derived
from the authenticated session. Missing and foreign resources MUST share the same 404
shape. Browser-supplied identity or tenant claims MUST NOT grant access. Any future
tenant model MUST originate in a confirmed identity decision and apply consistently.

Browser mutations, including login and logout, MUST validate trusted Origin and the
context-bound synchronizer CSRF token according to the documented session lifecycle.
Logout without a valid context MUST retain its specified idempotent behavior after
Origin validation. Production cookies MUST use `__Host-cytokine_session`, HttpOnly,
Secure, SameSite=Lax, Path=/, and no Domain. The HTTP development cookie exception MUST
be restricted to loopback and rejected in production. Sessions MUST enforce the
documented 30-minute idle and eight-hour absolute expiry; only the specified successful
authenticated mutations renew idle expiry. Reads, probes, polling, and heartbeats MUST
NOT renew it.

Private JSON, errors, and SSE MUST use `Cache-Control: no-store`. Logs, diagnostics, and
evidence MUST redact passwords, cookies, CSRF values, provider keys, prompts, and
transcripts. Public responses MUST expose message content and CSRF fields only through
their authorized contract responses, and session secrets only through the intended
Set-Cookie headers. Provider keys and private provider configuration MUST NOT be
serialized to the browser. Secret-bearing environment files MUST NOT enter source
control or browser bundles. Origin and client-network decisions MUST trust forwarded
headers only from configured proxies; wildcard credentialed CORS MUST NOT be enabled.

Rationale: session identity and stored ownership form the access boundary for all
private conversation state and inference requests.

### III. Atomic Acceptance and Durable Execution

Turn submission MUST commit the user message, assistant placeholder, queued run,
dispatch intent, chat update, and original idempotency response in one PostgreSQL
transaction before returning 202. A database constraint MUST enforce at most one
nonterminal run per chat. Services MUST serialize relevant chat/version changes and
use a consistent chat-then-run lock order when both records require locking.

Chat creation and turn submission MUST retain idempotency records for at least 24
hours, scoped by owner, operation/resource, and key. After authentication and ownership
checks, an unchanged replay MUST return the original status and body before evaluating
current version or active-run conflicts. A changed body MUST produce the agreed
conflict. Concurrent retries MUST NOT create duplicate committed messages or runs.
Unspecified client-message-ID collisions MUST be resolved through the recorded
contract decision before implementation.

Accepted work MUST survive API and worker restarts through durable jobs, renewable
leases, fencing epochs, deadlines, and reconciliation. Every worker write MUST verify
current lease ownership and epoch. Process-local task dictionaries or FastAPI
`BackgroundTasks` alone MUST NOT own accepted work. One async task MUST own one database
session; transactions and locks MUST NOT remain open during provider I/O or browser
streaming.

The run deadline MUST be 120 seconds from acceptance, including queue wait, under the
initial policy. Reconciliation MUST safely reclaim unstarted work and durably fail
interrupted running work while preserving partial content; it MUST NOT automatically
regenerate an interrupted run. Cancellation, completion, timeout, and failure MUST use
one authoritative terminal arbitration path, with exactly one terminal outcome,
consistent assistant status, cleared active slot, and updated chat version. Browser
disconnect MUST detach observation; only the cancellation route requests cancellation.
Tests and documentation MUST NOT claim exactly-once external inference.

Rationale: an acknowledged turn is a durable commitment even when requests, workers,
notifications, or provider connections fail.

### IV. Committed Events and Recoverable Observation

The event log MUST contain only the contract's `run.started`, `message.delta`,
`message.completed`, `run.completed`, `run.failed`, and `run.cancelled` variants.
Sequences MUST start at 1 and remain contiguous per run; SSE `id` MUST equal the payload
sequence and SSE `event` MUST equal its type. Each event MUST commit atomically with
its materialized run/message content and status, run sequence, and assistant watermark
before publication. Every event, including non-text events, MUST advance that watermark.
Successful completion MUST persist authoritative full content; failure and cancellation
MUST retain partial text with the matching terminal status. Exactly one terminal run
event MUST be committed.

SSE MUST read committed events in bounded batches without holding a database session
while yielding bytes. Replay and live catch-up MUST have no gap; notifications MAY
reduce latency but MUST NOT replace the durable log. Hydration MUST pair message content
with its own snapshot watermark, never substitute a newer separately fetched run
watermark. Reconnecting or polling MUST NOT start another generation.

Replay cursors MUST be validated before stream headers; `after` and `Last-Event-ID`
MUST agree when both are supplied. Invalid/future cursors MUST return the agreed 400
error; expired cursors MUST return 410 `EVENTS_EXPIRED` after ownership checks. Events
MUST be retained throughout the run and for at least 24 hours after termination. Final
message/run snapshots MUST remain available independently of replay cleanup.

Streams MUST send heartbeat comments and revalidate session/revocation/ownership at
least every 15 seconds. Unauthorized subscribers MUST be disconnected without
cancelling accepted work. Pre-header errors MUST use the safe HTTP envelope; generation
failures MUST be persisted as run events. Terminal replay MUST drain and close; EOF
alone MUST NOT be treated as successful generation.

Rationale: persisted output and its watermark let the frontend recover exact text and
terminal state after navigation, disconnect, or restart.

### V. Evidence Before Completion

A task MUST be marked complete only after its specified behavior is implemented,
meaningful required checks pass, and redacted evidence records the observed acceptance.
Stubs, fixtures, skipped tests, simulated provider results, configuration, and design
documents MUST NOT count as live feature completion. Failed, absent, blocked, or
unconfigured checks MUST remain visible rather than be reported as passing.

Verification MUST match the claim: schema/DTO tests for wire conformance; behavioral
HTTP tests for session, CSRF, ownership, and idempotency; actual PostgreSQL for locking,
uniqueness, rollback, and concurrency; separate API/worker processes for restart,
fencing, deadline, and terminal races; actual inference for model/context/stream/cancel
claims; and the frontend through staging HTTPS for cookie, edge, and user-journey
acceptance. SQLite, in-memory stores, and test providers MUST NOT substitute for those
acceptance environments. Critical security and durability behavior MUST have explicit
assertions rather than rely on coverage percentages.

Evidence MUST identify the command, environment, result, artifact or revision when
available, backend/frontend task mapping, limitations, and remaining dependencies,
following [task evidence](../../docs/templates/TASK_EVIDENCE.md) and
[release evidence](../../docs/templates/RELEASE_EVIDENCE.md). Tests MUST use disposable
databases and authorized throwaway accounts; migrations or reset tests MUST NOT target
shared or production databases.

Rationale: local fixtures and mock frontend success cannot prove a durable backend or
a working joint release.

## Architecture and Scope Constraints

- The v0.1 scope MUST remain the existing frontend's five capabilities: working
  application integration, cookie sign-in, owned chat history, model selection, and
  durable text chat with recovery. RAG, uploads, tools, approvals, orchestration graphs,
  signup, account recovery, sharing, and chat management beyond the current contract
  MUST remain deferred as recorded in [Tasks](../../docs/Tasks.md).
- The implementation MUST remain a small independent typed Python package using thin
  FastAPI routers, explicit Pydantic public DTOs, transaction-owning application services,
  persistence repositories, and a narrow provider adapter. API and worker MUST be
  separate process roles from one codebase. PostgreSQL with SQLAlchemy async sessions
  and reviewed Alembic migrations MUST provide durable state and jobs. A managed queue
  MAY be adopted through a recorded decision while preserving database claim/fencing
  semantics; Cloud Tasks and a specific production database service are unconfirmed.
- The Python 3.14 target MUST be verified for dependency/platform compatibility in
  B00.2 before adoption. B00.2 MUST pin the exact supported runtime and compatible minimal
  dependency/tool graph with a uv lockfile. Code MUST use four-space indentation,
  `snake_case` modules/functions, `PascalCase` types, UTC-aware timestamps, explicit
  timeouts, and established security libraries.
- Provider routes and credentials MUST stay server-side behind an allowlisted adapter
  with pooled async HTTP, bounded context/output/buffers, explicit deadlines, safe error
  translation, and cancellation cleanup. Actual model aliases and limits MUST be
  verified before live promotion. Missing required live configuration MUST fail
  explicitly; deterministic providers MUST remain test-only with no silent fallback.
- Changes MUST stay inside `Back-End/`. The sibling frontend and Open WebUI checkouts
  MUST remain read-only unless the user authorizes changes. Open WebUI MUST remain a
  reference: do not import `open_webui`, run its startup scripts, share its database, or
  copy its application wholesale. Before source reuse, record exact files/revisions,
  applicable terms/notices, dependencies, and adaptation rationale in
  [reference analysis](../../docs/REFERENCE_ANALYSIS.md).
- Production integration MUST use one HTTPS origin, route `/api/*` before the SPA
  fallback, preserve JSON API errors and frontend deep links, and permit unbuffered SSE
  with suitable heartbeat/connection lifetimes. Health/readiness endpoints MUST remain
  operational endpoints separate from the 14 browser operations. Migrations MUST run
  as a controlled release step with compatible API/worker rollout and rollback.
- Observability MUST use safe request/run identifiers and content-free logs/metrics for
  queue wait, first token, provider duration, cancellation, reconciliation, and replay.
  Shared throttling/concurrency limits MUST work across replicas. Capacities, retention,
  backup/restore, and alert thresholds MUST be measured or resolved before release;
  frontend render targets MUST NOT be presented as inference SLOs.

## Delivery Workflow and Release Gates

Implementation MUST follow [AGENTS.md](../../AGENTS.md),
[Architecture](../../Architecture.md), and the
[coding workflow](../../docs/CODEX_GUIDE.md). Select one ready unchecked task from
[Tasks](../../docs/Tasks.md), preserve the B00–B05/T00–T07 mappings and stable IDs, and
follow `B00 → B01 → B02 → B03 → B04 → B05 → I01–I04`. Model catalog/adapter work MUST
precede chat sending. Each increment MUST include behavior, required migrations and
checks, and evidence before its task status changes. Reviewer-owned frontend and
release markers MUST NOT be changed as a side effect.

Assumptions, unresolved external prerequisites, and their actual resolution MUST be
recorded in [integration decisions](../../docs/INTEGRATION_DECISIONS.md). Changes to
identity/tenancy, persistence, transport, or public behavior MUST include a focused ADR
and any coordinated contract update. Unavailable live dependencies MUST NOT stop
independent local work or be disguised as resolved ownership, aliases, signoff, or
deployment. They MUST continue to block the corresponding live promotion gates.

At adoption, this repository contains documentation and a contract snapshot; it has no
implemented API, worker, migration harness, or locked Python application. Documentation
changes MUST run `python3 scripts/check_docs.py` and
`python3 scripts/check_contract_snapshot.py`. The locked install, Ruff, type checking,
pytest unit/contract/PostgreSQL integration suites, migrations, and real-process fault
suite MUST become required checks as B00.2/B00.3 implement their harnesses, following
[verification plan](../../docs/TESTING.md). Proposed commands MUST NOT be cited as executed checks.

Joint v0.1.0 promotion MUST satisfy [Release](../../docs/Release.md): reviewed contract
acknowledgments, B00–B05 acceptance, actual inference evidence, same-origin HTTPS edge
checks, frontend live HTTP/browser journeys with additional restart/race coverage, and
operational migration/rollback/backup evidence. Tests that perform live writes MUST be
within an authorized test environment. A candidate MUST identify immutable API/worker,
frontend, contract, runtime/lockfile, migration, model, and edge revisions plus actual
responsible owners. Tagging or deployment MUST remain within the user's authorized
release scope. Adoption of this constitution MUST NOT complete an implementation task
or grant a release approval.

## Governance

This constitution governs backend specifications, plans, implementation, task review,
and release decisions. Exact public shapes remain defined by the pinned contract;
implementation detail and acceptance remain in the linked architecture, tasks, and
testing documents. Conflicting documents MUST be reconciled through an explicit
decision or amendment before dependent implementation, rather than silently weakening
a principle, schema, or acceptance gate.

Every specification and plan MUST record a constitution compliance check. Task and PR
reviews MUST verify applicable principles, backend/frontend task traceability,
contract/migration impact, observed checks, and outstanding prerequisites. A review
MUST identify any deviation and require its resolution before claiming compliance.
No fixture, automated check, or documentation update can substitute for an actual
review acknowledgment or authorize changes outside the project boundary.

Amendments MUST state the rationale, affected principles/documents/tasks, compatibility
and migration effects, required evidence, previous/new version, and amendment date.
They MUST be reviewed by the responsible project maintainers; changes to the browser
contract MUST also follow the coordinated frontend/backend workflow. No named owner or
approval is implied until recorded. Dependent guidance MUST be checked for consistency
and any required follow-up tracked explicitly.

Constitution versions MUST use semantic versioning: MAJOR for incompatible principle
removal or redefinition, MINOR for new principles/sections or materially expanded
obligations, and PATCH for clarifications without changed obligations. Ratification
records initial adoption; amendment dates change when this document changes. Version
1.0.0 establishes the first filled constitution on 2026-12-05; constitution versions
are independent of backend releases and frontend contract versions. Temporary Sync
Impact Reports MUST be removed before the amended file is committed.

**Version**: 1.0.0 | **Ratified**: 2026-12-05 | **Last Amended**: 2026-12-05
