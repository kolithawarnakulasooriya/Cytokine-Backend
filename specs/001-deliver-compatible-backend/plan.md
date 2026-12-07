# Implementation Plan: Deliver the Compatible Cytokine Backend

**Branch**: `001-deliver-compatible-backend` is Spec Kit's logical feature label; no Git branch/repository was created. | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

**Input**: `specs/001-deliver-compatible-backend/spec.md`, constitution 1.0.0, [Architecture](../../Architecture.md), [31-task roadmap](../../docs/Tasks.md), [release guide](../../docs/Release.md), and unchanged browser agreement `0.1.0-provisional.1`.

**Status**: Phase 0 research and Phase 1 design, with the subsequently generated [execution checklist](tasks.md) now available. Runtime implementation, credential-policy approval, actual-service verification, and release remain pending. Product/live entry gates below are binding; planning does not infer an answer to the unfinished account-source clarification.

Implementation checkpoint, 2026-12-06: [T001–T028 local foundation evidence](../../docs/evidence/B00.md) is now available. The design below records the earlier planning baseline; T029 account source still gates authentication.

## Summary

Build one small Python application package with separate FastAPI API and durable worker process roles. PostgreSQL owns user/session/chat/message/run/job/idempotency/event/replay state. A server-only approved-model adapter connects to the actual private inference route. Preserve all 14 existing `/api/v1` operations, required nullable shapes/wrappers, six committed event types, and the frontend's model/history/session/recovery behavior.

The user confirmed **one organization, private conversations per user**. Local credentials are the existing provisional design profile, not a user-confirmed choice; affected B01 work requires the account-source decision. No public registration, organization-management surface, or tenant selector is introduced. The implementation delivers B00 → B01 → B02 → B03 → B04 → B05 → I01–I04, with the model boundary before accepted chat sending.

Core correctness is transactional acceptance plus immutable replay, an execution-start marker committed before provider calls, database-clock deadlines, leased/fenced authority, one terminal arbitration path, and event/content/watermark commits before SSE publication. Replay uses the same durable ordered log for old/new output, with short subscriber leases protecting retention cleanup. Browser disconnect releases observation only.

All 31 roadmap tasks are mapped below. F01–F05 and R01–R05 remain deferred candidates exactly as bounded in the spec; this plan adds no upload, retrieval, tool, approval, sharing, or expanded account feature.

## Technical Context

**Language/Version**: Standard CPython 3.14; exact supported patch selected/pinned and tested in B00.2. Read-only research observed a local Conda interpreter, not an adopted deployment runtime.

**Primary Dependencies**: FastAPI + Pydantic v2/settings + Uvicorn; SQLAlchemy async + psycopg + Alembic; pooled HTTPX; established Argon2id for the provisional local-account profile; standard secret/hash/signing primitives. Development: uv, Ruff, mypy, pytest/AnyIO, jsonschema with local reference registry/format checks. Current candidate metadata and alternatives are in [research](research.md); no resolved lock exists yet.

**Storage**: PostgreSQL operational data and durable jobs. PostgreSQL 17 is the design/test-major candidate; B00.2/platform review verifies the exact version/image and production-major alignment. Cloud SQL is a deployment direction, not an assumed provisioned resource. No SQLite for concurrency acceptance, Redis/broker correctness dependency, object storage, or vector index is required for v0.1.

**Testing**: Typed DTO/schema fixture checks; unit/provider/config/state tests; HTTP/PostgreSQL ownership/idempotency/transaction tests; independent API/worker fault/concurrency/retention suites; actual inference adapter checks; existing frontend live HTTP/Playwright smoke plus missing durability journeys through staging HTTPS. Required tests fail on absent tests/configuration rather than silently passing/skipping.

**Target Platform**: Linux service/container deployment; local macOS developer workflow. API/worker are distinct processes using one codebase and verified PostgreSQL. Same-origin HTTPS edge serves the sibling static frontend and routes API before its `200.html` fallback. Actual host/origin/platform/backup resources remain I01–I04 inputs.

**Project Type**: Independent application BFF/web service with operator-only CLI and a durable single-turn worker. The existing frontend stays in the sibling repository and is read-only for this task.

**Performance Goals**: Fixed 120-second run deadline from acceptance including queue wait; liveness/session authorization checks at most 15 seconds apart. No fabricated throughput/first-token latency SLO: measure queue and provider latency separately in B02.3/I03. Proposed development bounds: one execution slot per worker, two active runs per user across replicas, four streams/user and 64/API process, at most 100 events and 1 MiB encoded frames per replay batch, 30-second job/subscriber leases with five-second renewal, one-second polling, five-second send timeout. Shared admission gates make per-user limits effective across replicas. Production bounds require measured review.

**Constraints**: Single organization and strict user ownership; cookie/CSRF lifecycle with 30-minute idle/eight-hour absolute session expiry; unchanged public contract and original acknowledgments; atomic accepted pair/run/job persistence; no automatic regeneration of interrupted running work; exact committed partial text/status and contiguous run sequence; no DB session across network waits; private responses no-store; no content/secrets in diagnostics. Keep every encoded SSE frame ≤1 MiB, matching the actual frontend parser; delta target 64 KiB and proposed raw assistant cap 128 KiB leave completion-encoding headroom.

**Scale/Scope**: Five frontend capabilities, seven specification stories, 50 functional requirements, 11 outcomes, 31 source implementation tasks, 14 browser operations, six event variants, 194 fixture cases, 18 scenario obligations, and 10 deferred items. Acceptance workloads include >30 chats, >50 messages, and 20 sequential/10 concurrent same-action retries; these do not establish production capacity.

**Decision Boundary**: Technical mechanisms are selected in research. Account source, exact normalization/collision/model-grant approval, real models/budgets, transcript/backup retention and recovery objectives, production capacity/hosting/owners remain named task entry/promotion gates, not blank implementation choices or fabricated approvals. The user requested planning before answering the second clarification; changing the provisional account profile later can require auth/provisioning/migration rework.

## Constitution Check

*Gate: evaluated before research and re-evaluated against the Phase 1 design. PASS means the design honors the principle; it does not mean a runtime or live release passed.*

| Constitution gate | Before research | After design / evidence target |
| --- | --- | --- |
| I. Frontend compatibility | PASS: root snapshot remains authoritative; no alternative protocol selected | PASS: [bindings](contracts/bindings.json), [HTTP](contracts/http.md), and [events](contracts/events.md) preserve 14 operations/six events/nulls/wrappers; B00/B01–B05 runtime conformance still required |
| II. Server identity/private data | PASS: username sessions, owner filters, single organization; credentials provisional | PASS: session lifecycle, no-store, Origin/CSRF, secret redaction and owner-consistent relations in [data model](data-model.md); account-source entry gate retained |
| III. Atomic durable accepted work | PASS: independent worker/PostgreSQL design, no process-only task ownership | PASS: same-transaction retry/turn/job acceptance, chat→run→job locking, start marker, epoch/lease/deadline checks, common terminal arbitration; separate-process tests specified |
| IV. Committed recoverable output | PASS: persisted ordering/watermarks and snapshot recovery required | PASS: bounded session-free replay, floor/lease cleanup semantics, exact public events, frame cap and revoked-reader watchdog; no seventh event |
| V. Evidence before completion | PASS: documentation only; all source tasks open | PASS: [quickstart](quickstart.md) distinguishes available/future checks and controlled/live evidence; no application or release success claimed |
| Scope/architecture/reference boundary | PASS: thin Python BFF/services/repositories/adapter and worker; no future features | PASS: one package, no upstream import/copy/runtime, no sibling edits, no tenant/admin/RAG expansion |
| Release/migration governance | PASS: compatible additive upgrades and actual live evidence required | PASS: controlled migration, immutable compatible artifacts, backup/rollback and I01–I04 promotion gates remain pending |

No constitutional violation is requested or justified. A product/live entry gate is not an exception that permits bypassing the constitution. If an approved identity/contract/deployment decision changes this design, reconcile the affected spec/ADR/plan before dependent work.

## Project Structure

### Documentation (this feature)

```text
specs/001-deliver-compatible-backend/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── validation.md
├── contracts/
│   ├── README.md
│   ├── bindings.json
│   ├── http.md
│   ├── events.md
│   ├── worker.md
│   └── operations.md
├── checklists/requirements.md
└── tasks.md                         # subsequent speckit-tasks output; all tasks unchecked
```

### Source Code (repository root)

The following is the implementation target, not application code present at this planning stage.

```text
pyproject.toml / uv.lock / .python-version
compose.yaml                         # disposable PostgreSQL developer/test service
alembic.ini
migrations/                          # explicit reviewed revisions
src/cytokine_backend/
  __init__.py
  main.py                            # create_app and pooled-resource lifespan
  config.py                          # explicit safe settings, no real-mode fallback
  cli.py                             # operator-only provisioning/catalog grants
  api/
    dependencies.py
    middleware.py
    errors.py
    routers/{auth,models,chats,runs}.py
    schemas/{auth,models,chats,runs,events,errors}.py
  domain/{entities,run_state,errors}.py
  services/{auth,models,chats,turns,events}.py
  persistence/
    database.py
    tables.py
    repositories/{users,sessions,models,chats,runs,jobs,idempotency,events,subscriptions}.py
  providers/{base,openai_compatible}.py
  security/{passwords,sessions,csrf,rate_limits,cursors}.py
  worker/{main,dispatcher,execute_turn,reconcile}.py
tests/
  unit/
  contract/
  integration/                       # registered concurrency/process_fault/replay groups
  fixtures/                          # local-only provider doubles and disposable data
contracts/frontend/                  # existing immutable authoritative snapshot
contracts/upstream-lock.json         # existing source identity/hash lock
.github/workflows/ci.yml              # future actual check wiring
```

**Structure Decision**: Keep public HTTP parsing/DTOs in thin routers, transaction ownership in application services, concrete DB operations in repositories, and provider I/O in the adapter. Worker uses the same domain/services without fake HTTP requests. Each async request/watchdog/execution task owns its session. The root snapshot is consumed directly; feature contracts bind it rather than duplicate it. Local credential verification is a narrow replaceable boundary, not a general enterprise identity framework.

## Complexity Tracking

No constitutional violations; no exception entries. Separate API/worker roles, repositories, replay leases, shared quota counters and transaction boundaries are required by restart/replay/ownership requirements. A mandatory broker, Redis correctness dependency, generic orchestration platform, multi-tenant hierarchy, and future retrieval infrastructure are intentionally excluded. Research records the alternatives and conservative failure tradeoffs.

## Phase 0 — Research and Decision Resolution

[research.md](research.md) records decisions, rationale, alternatives, primary sources and limitations for runtime compatibility, provisional credentials, model grants/budgets/DTOs, DB acceptance/authority, replay/cleanup, bounded operation and evidence gates. The skill-directed research agents reviewed dependency/runtime and durability/concurrency independently; neither edited code, installed dependencies, started services, or claimed actual inference/DB verification.

Decisive refinements beyond the initial architecture:

1. Non-null idempotency scope and reservation in the same acceptance transaction; immutable original response read after conflict settlement.
2. Persistent execution-start marker before provider I/O; a crash immediately after the marker fails conservatively rather than regenerating.
3. Extend common lock order to jobs; recheck DB wall-clock deadline after lock waits.
4. Canonical job authority tuple and rollback-safe per-run event counters.
5. Precise replay floor plus renewable subscriber leases so terminal cleanup cannot remove unread paged replay after successful preflight.
6. Independent authorization/send watchdogs and no connection held while streaming.
7. Existing frontend's actual 1 MiB frame ceiling, including a complete final answer with JSON escaping.

No user answer or real deployment fact was supplied by research. The pending account decision is not silently converted into acceptance of local credentials.

## Phase 1 — Design and Contracts

- [Data model](data-model.md): entity fields, owner/role/null/unique/FK constraints, canonical leases, session/retry/event/replay lifecycles, lock ordering, and migration ordering. No table/migration implementation is included.
- [HTTP/events](contracts/README.md): root public schema bindings and detailed stateful obligations. Exactly fourteen browser operations and six event variants; operational health/CLI/internal jobs are separately identified.
- [Worker](contracts/worker.md): run-identity delivery, atomic start claim, fenced writes, deadline/cancellation, provider normalization and duplicate-delivery behavior; no browser execution callback.
- [Operations](contracts/operations.md): proposed operator commands/settings, origin/session rules, resource bounds, readiness, migration and rollout boundaries.
- [Quickstart](quickstart.md): currently runnable documentation checks and gated future setup/validation commands through local PostgreSQL, separate processes, actual inference, HTTPS and upgrade/rollback.

### Migration sequence

Identity/session/throttle; approved catalog/grants; chat/message/idempotency foundations; run/job/event/subscriber state and deferred circular constraints. Extend schema additively. Migrate once in a controlled role before compatible API/worker deployment; no schema mutation on imports or each startup. Every intermediate migration is tested on disposable PostgreSQL. No legacy Open WebUI data migration/import is implied.

### Runtime lifecycle

API startup validates settings/migration readiness and creates pooled async resources; shutdown detaches observers and closes clients without cancelling accepted work. Worker startup claims/reconciles persisted jobs, commits execution start before I/O, monitors lease/cancel/deadline, and persists normalized output. Shutdown stops new claims and follows bounded completion/reconciliation; abrupt death is tested separately. Retained DB state is authoritative across all restarts.

## Delivery and Source-Task Traceability

This is phase sequencing for the existing roadmap, not the generated execution checklist. Each row preserves one source task; the subsequent [execution checklist](tasks.md) expands work while retaining these IDs and spec requirement links. All implementation paths in this table remain planned files unless already present.

| Source task / milestone | Planned implementation focus | Required validation / evidence |
| --- | --- | --- |
| B00.1 / M0 | Review source agreement, `research.md` gated policies and integration decision register | 14 operations/six events mapped; actual decisions/acknowledgments recorded, account/collision/grant assumptions not fabricated |
| B00.2 / M0 | `pyproject.toml`, uv lock/runtime, Compose, main/config/errors, health, package/commands | Clean locked install, safe configuration failure, exact runtime/DB compatibility, JSON error/no-store/request ID; no-tests success prohibited |
| B00.3 / M0 | Alembic setup, `tests/contract`, PostgreSQL fixtures, CI workflow | 194 fixture verdicts and 18 scenario definitions; local-only schema formats/refs, missing-test/DB/drift failure, empty-to-head upgrades |
| B01.1 / M1 | User/credential/session tables, password/session security, provisional operator CLI | Two users, normalized uniqueness, protected credentials, revocation and persistence; account-source gate before credential-specific code |
| B01.2 / M1 | Auth router/DTOs and `services/auth.py` | Four exact operations, rotated context, generic credential failure, bodyless logout, original session preservation on CSRF bootstrap |
| B01.3 / M1 | CSRF/origin dependencies and idle/absolute/session policy | Forged/missing context denial, origin policy, no read/heartbeat renewal, unsafe production cookie rejection |
| B01.4 / M1 | Shared throttle repository/security and redaction | Replica-wide bounded attempts, generic account behavior, Retry-After, no secret-bearing validation/log input |
| B01.5 / M1 | Auth HTTP/PostgreSQL suite and `docs/evidence/B01.md` | Two-user lifecycle, logout uncertainty, restart, expiry and real frontend proxy; HTTPS gate remains I01 |
| B02.1 / M2 | Catalog/grants tables, model router/services/DTOs and operator model sync/grants | Approved/default/forbidden/unavailable/empty cases, private route/key exclusion, tombstoned saved choice |
| B02.2 / M2 | Provider protocol and pooled OpenAI-compatible adapter | Fragmented stream/error/cleanup/timeouts, verified budget interface, no URL/history override or fallback |
| B02.3 / M2 | Authorized actual-provider diagnostics and `docs/evidence/B02.md` | Actual aliases/counting/tokenizer/context/output/Stop behavior, queue/first-output distinction; no guessed deployment |
| B03.1 / M3 | Chat/message/idempotency schema and Alembic revisions | Owner-consistent FKs, sequence/client identity uniqueness, role nulls, no upstream schema import |
| B03.2 / M3 | Chat list/create/read services/repositories/DTOs | >30 chats, tied times, literal title search, query-bound cursor, foreign 404, original creation acknowledgment |
| B03.3 / M3 | Saved-model PATCH and message pagination | Version/active-run conflicts, >50 messages, required nulls, saved selection and ordering after restart |
| B03.4 / M3 | Non-null scoped idempotency reservation/replay/cleanup | Concurrent/lost creation result, same-key changed body, cross-scope isolation, no stranded reservation, 24-hour minimum |
| B03.5 / M3 | Stored context/sequence/title/rollback primitives and B03 evidence | No partial acceptance, restart/concurrency integrity, contract-valid snapshots; no fabricated turn success before B04 |
| B04.1 / M4 | Run/job/event schema, domain state and partial unique constraints | Illegal transitions, terminal arbitration, consistent chat→run→job order, stale-epoch and same-chat run denial |
| B04.2 / M4 | `services/turns.py` and submit DTO/router | Atomic accepted pair/run/job/chat/retry result, context/version/model/user limits, original replay before current conflicts |
| B04.3 / M4 | Worker dispatcher/executor and committed event services | Start marker before provider, independent roles, duplicate delivery, two workers, no stale or duplicate commit |
| B04.4 / M4 | Run status/Stop route and common terminal service | `{run}` wrappers, queued/running/terminal Stop, completion race, no observer-cancel coupling |
| B04.5 / M4 | Reconciler, lease/cancel/deadline watchdogs | API/worker death, expired authority, queue-inclusive deadline, no automatic regeneration, late lock-wait result denial |
| B04.6 / M4 | `tests/integration` process/concurrency suite and B04 evidence | Five fault positions, original acknowledgment, partial status, one terminal result, actual inference evidence distinguished |
| B05.1 / M5 | Atomic event/materialized snapshots and strict event DTOs | Six variants, transactional contiguous counters, rollback injection, non-text watermark, full-content completion |
| B05.2 / M5 | SSE router/service/subscriber quotas/watchdogs | Ordered bounded replay/live reads, no DB session during send/wait, correct frame ceiling, slow/multiple reader isolation |
| B05.3 / M5 | Replay-floor/lease retention service and snapshot recovery | Exact invalid/expired/floor cases, cleanup/preflight race, active protection, 24-hour terminal minimum, no text duplication/loss |
| B05.4 / M5 | Subscription revalidation and safe detach | Revocation/expiry while blocked, access checks at most 15 seconds, no idle renewal or server cancellation |
| B05.5 / M5 | Actual BFF/frontend recovery suite and B05 evidence | UTF-8/EOF/refresh/navigation/late replay/Stop/restart without another generation; local vs HTTPS separated |
| I01 / M6 | Chosen platform edge/host configuration and evidence | Actual HTTPS cookie/deep link/API-before-SPA/no-store/unbuffered output and trusted proxies |
| I02 / M6 | Existing frontend live checks plus backend missing fault cases | All five journeys, two-user denials, restart/timeout/retention/races; evidence for T089/T090/T093 through owning workflow |
| I03 / M6 | Measured capacities/telemetry, backup/recovery and compatible upgrade/rollback | Real model load/queue/first-token/Stop, safe shutdown/redaction, retention and recovery objectives, dependency/container review |
| I04 / M6 | Immutable reviewed candidate/release evidence and authorized rollout procedure | Compatible versions, known limits, actual owners, rollback and post-rollout smoke; no pre-approved deployment/tag |

M0–M5 labels remain `0.1.0-dev.1` through `0.1.0-dev.6`, M6 `0.1.0-rc.1`; joint `0.1.0` requires issued-release evidence. No extra frontend releases or committed RAG date/version are invented.

## Validation and Evidence Strategy

The [quickstart](quickstart.md) defines staged validation. Critical contracts/authorization/atomicity/idempotency/replay/fault assertions are mandatory regardless of coverage percentage. Python contract checks explicitly validate formats/local references and actual response/event schemas; fixture parsing alone is insufficient. PostgreSQL integration cannot use a SQLite substitute. The fault harness manages only its own disposable processes/DB; live tests require actual authorized throwaway environments.

Use source requirement ranges from the spec's task mapping. Keep all 18 baseline scenarios as behavioral obligations, not checked-in assertions that they were observed. Add the researched crash/cleanup/deadline/blocked-reader cases. Actual frontend smoke is not full durability coverage. No package install, migration, service start, live test, deployment, or application success is claimed by this planning work.

Record command/environment/revision/outcome/limitations with the existing task/release evidence templates. [Design validation](validation.md) records only this command's artifact/link/coverage/bindings/root-integrity checks; source implementation checkboxes and release-owned markers remain unchanged.

## Entry Gates and Remaining Risks

| Gate / risk | Decision status and required action | Earliest affected work |
| --- | --- | --- |
| Account source | Clarification unanswered; local credentials are provisional. Confirm local vs company directory and normalize/migrate consistently; do not claim a second A answer | Credential-specific B01.1/B01.2; foundation/contract work can proceed |
| Client UUID under new retry key | Proposed 409 existing conflict, no second turn; coordinated semantics review before implementing | B00.1/B04.2 |
| Model grants/default/budgets | Explicit grants are proposed, actual model/token policy unverified; review policy and verify actual adapter | B02.1/B02.3, live turns |
| Exact runtime/package/PostgreSQL versions | Metadata supports a candidate; resolve/pin/install/scan and verify selected Linux target/production major | B00.2 |
| Provider start/stop uncertainty | Persist start before I/O; failure may occur even if no external call left. Socket closure cannot guarantee compute termination | B04 fault tests and live provider evidence |
| Transcript/backups/recovery objectives | Required policy/measured rehearsal, not guessed indefinite or zero-loss promise | I03/I04 |
| PostgreSQL poll/fairness/resource load | Bounded initial design, no claimed throughput; measure stream/claim/admission/lease load across replicas | B04/B05 and I03 |
| HTTPS host/origin/private route/actual owners | External resources and authorization not available from documentation; actual evidence required | B02.3, I01–I04 |
| Generic code/contract drift | Root contract is the structural authority; design proposals do not modify or approve it | Every affected implementation task |

Unanswered product decisions are explicitly gated, not errors hidden by a false technical answer. If the selected profile changes, update affected design/contract decisions before dependent implementation. The planning command stopped after Phase 1; the subsequent [execution checklist](tasks.md) is now generated, and `speckit-implement` can begin its ready foundation tasks while preserving the gates.
