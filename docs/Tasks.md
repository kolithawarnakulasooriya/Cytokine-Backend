# Cytokine Backend Implementation Tasks

Status: local foundation implemented, 2026-12-06. Execution T001–T028 have [observed evidence](evidence/B00.md); authenticated browser features, worker and live acceptance remain pending. Full B00.1 agreement and B00.2's worker entrypoint remain open. Target joint release: **v0.1.0**, matching the [frontend roadmap](../../Front-End/docs/TASKS.md) and [frontend release guide](../../Front-End/docs/RELEASE.md).

The [feature specification](../specs/001-deliver-compatible-backend/spec.md) defines user outcomes and acceptance for all 31 implementation tasks and records all 10 deferred items. Its task-to-requirement table preserves this roadmap's IDs; specification review does not complete implementation or release acceptance.

The [implementation plan](../specs/001-deliver-compatible-backend/plan.md) and its design artifacts define the technical sequence and validation targets. Use the [150-task execution checklist](../specs/001-deliver-compatible-backend/tasks.md) with `speckit-implement`; it preserves this roadmap's IDs, open implementation markers, and pending product/live gates. The foundation MVP is T001–T028; credential-specific work requires the unresolved account-source decision at T029.

## 1. Traceability and order

The frontend's T00–T07 and B00–B05 identifiers retain their original meaning. Backend subtasks extend the original B IDs with a decimal suffix; they do not reuse frontend T001–T093 execution IDs. Frontend checked tasks describe its local demo, not this backend's completion.

| Frontend capability / roadmap | Frontend detailed tasks | Backend dependency | Backend milestone |
| --- | --- | --- | --- |
| T00 boundaries and B00 contract | T001–T023 prerequisite track | B00.1–B00.3; actual owners/platform decisions | M0 |
| FR-01 / T01 working template | T024–T035 | B00 foundation, routing/configuration; I01 edge integration | M0, M6 |
| FR-02 / T02 cookie authentication | T036–T045 | B01.1–B01.5 | M1 |
| FR-05 / T05 model selection | T056–T064 | B02.1–B02.3; B03 model persistence | M2, M3 |
| FR-03 / T03 chat list | T046–T055 | B03.1–B03.5 | M3 |
| FR-04 / T04 chat interface | T065–T083 | B03–B05 durable turns/events | M4, M5 |
| T06 quality and actual-service evidence | T084–T090 | B01–B05 verification, I01–I03 | M6 |
| T07 candidate and release | T091–T093 | I04 and all [release gates](Release.md) | M6 / joint v0.1.0 |

Implement `B00 → B01 → B02 → B03 → B04 → B05 → I01–I04`. This orders model selection before final chat sending, as the frontend requests. B03 defines the turn persistence primitives; B04 activates atomic acceptance and execution. Do not expose a success-returning turn stub during M3.

Each task needs implementation, relevant verification, a redacted evidence record under `docs/evidence/`, and synchronized contract/docs. A milestone is complete only when all its tasks meet acceptance. Live prerequisites may remain pending while local tasks proceed; they block promotion, not useful independent coding.

## 2. M0 — B00 contracts and Python foundation

Target backend label: `0.1.0-dev.1`. Depends on no application implementation. Frontend mapping: T00, B00, T01 and the prerequisite track.

- [ ] **B00.1 — Review the exact browser baseline.** Read `contracts/frontend/`, `docs/API_CONTRACT.md`, and `docs/INTEGRATION_DECISIONS.md`. Resolve or explicitly retain provisional username normalization, identity/tenant scope, model policy, origin, provisioner, client-message-ID collision behavior, and safe worker-failure code. Record actual review acknowledgments and immutable revision; do not infer agreement from this task request. Acceptance: all 14 operations/six events mapped, differences documented, required live owners remain visible.
- [ ] **B00.2 — Establish the Python package and repeatable local runtime.** Create `pyproject.toml`, `uv.lock`, `.python-version`, `src/cytokine_backend/main.py`, `config.py`, `api/errors.py`, a local PostgreSQL `compose.yaml`, and explicit API/worker command entrypoints. Configure Ruff, a type checker, pytest/AnyIO, test-only provider injection, app lifecycle/client cleanup, request IDs, safe validation/error responses, no-store private API headers, and operational health/readiness routes. Pin versions after compatibility/advisory review and record them. Acceptance: clean locked install, startup/config failure checks, real PostgreSQL connectivity, unknown API JSON 404, no-tests failure, and no provider secret in diagnostics.
- [X] **B00.3 — Add contract, migration, and CI harnesses.** Create `tests/contract/`, PostgreSQL integration fixtures, Alembic configuration, and `.github/workflows/ci.yml`; run schema-positive/negative fixtures using a local-only JSON Schema resolver. Map generated FastAPI paths/DTOs to the agreed baseline while keeping incomplete routes unavailable. Acceptance: the 194 fixture verdicts and 18 scenario definitions are inventoried; static fixtures are distinguished from behavioral scenarios; required checks fail on schema drift, absent tests, or missing DB; forward migration harness works. CI configuration alone is not a remote CI result. Evidence: [contract harness](evidence/B00-contracts.md), [service setup](evidence/US1-setup.md), and [local acceptance](evidence/B00.md).

**Checkpoint:** M0 supplies developer tooling and contract protection. It does not supply authenticated conversations. Keep full B00 acceptance pending until real agreement and conformance exist.

## 3. M1 — B01 username sessions and CSRF

Target backend label: `0.1.0-dev.2`. Depends on M0. Frontend mapping: FR-02/T02, detailed T036–T045.

- [ ] **B01.1 — Add users, credentials, sessions, and operator provisioning.** Create `persistence/tables.py`, initial Alembic revisions, `security/passwords.py`, `security/sessions.py`, and `cli.py`. Apply agreed unique username normalization, active-user checks, established password hashing, protected server-side session/CSRF storage, and expiry indexes. Accept provisioning passwords through a secure prompt/input channel, never source or command-line literals. Acceptance: two provisioned users, duplicate normalized names rejected, no plaintext password/session persistence, migrations verified on PostgreSQL.
- [ ] **B01.2 — Implement the four auth operations.** Create `api/routers/auth.py`, `api/schemas/auth.py`, and `services/auth.py`; implement bootstrap, login/session rotation, restoration, generic invalid credentials, and bodyless 204 logout. Acceptance: exact schemas/status/cookie attributes, old context invalidation, pre-login context preservation rules, password byte preservation, valid-session logout CSRF and expired-context idempotent logout.
- [ ] **B01.3 — Enforce Origin/CSRF and expiry.** Create `security/csrf.py` and shared identity dependencies; enforce JSON mutations, allowed-origin comparison, synchronizer token rotation, 30-minute idle/eight-hour absolute expiry, and renewal only for successful authenticated mutations listed in Architecture. Acceptance: forged/missing Origin/CSRF rejected; cross-origin mutations cannot succeed; probes/streams do not extend idle life; production rejects HTTP cookie exceptions.
- [ ] **B01.4 — Add shared login throttling and secret redaction.** Create `security/rate_limits.py`; select numeric limits/windows and trusted-proxy behavior in decisions. Counters must remain effective across replicas; use a short-lived shared PostgreSQL counter implementation initially or a reviewed shared store. Acceptance: 429 with Retry-After, generic unknown-user/wrong-password responses with dummy verification, bounded CPU/attempts, no passwords/session/CSRF values in errors or logs.
- [ ] **B01.5 — Verify auth lifecycle and frontend connection.** Add auth unit/HTTP/PostgreSQL tests and `docs/evidence/B01.md`; exercise two users, rotation, revocation, restart, expiry, malformed JSON, throttling, and logout uncertainty. Connect the frontend's real mode to the local API once endpoints are ready. Acceptance: real cookie/CSRF behavior matches the frontend; local HTTP evidence is labeled; HTTPS cookie acceptance stays in I01.

## 4. M2 — B02 authorized model catalog and inference adapter

Target backend label: `0.1.0-dev.3`. Depends on M1. Frontend mapping: FR-05/T05, T056–T064; private adapter supports T04 later.

- [ ] **B02.1 — Implement catalog policy and GET /models.** Create `services/models.py`, `api/routers/models.py`, and model DTOs. Resolve approved model metadata/server default with exact IDs, nullable context window, availability, and chat/streaming capabilities. Acceptance: unavailable/empty/error/default/forbidden cases pass, access policy applies per identity, no endpoint/key/private metadata serialized.
- [ ] **B02.2 — Implement the provider boundary.** Create `providers/base.py` and `providers/openai_compatible.py` with a pooled async client, allowlisted URL, exact model mapping, timeouts, delta decoder, cancellation cleanup, and safe error translation. Keep deterministic fake providers in test-only wiring. Acceptance: controlled stream fragmentation/error/timeout tests; arbitrary browser URL/history/system fields rejected at the public boundary; no silent mock fallback.
- [ ] **B02.3 — Verify the actual inference route.** From a permitted server environment, check discovery/served aliases, streaming, tokenizer/context/output budgeting, upstream cancellation behavior, and unavailable-model behavior; record redacted evidence in `docs/evidence/B02.md`. Acceptance: actual IDs and limits recorded, no guessed alias treated as live, private route/key stays server-side. This task remains pending if private connectivity is unavailable; deterministic provider tests do not complete it.

## 5. M3 — B03 persisted chats and idempotent creation

Target backend label: `0.1.0-dev.4`. Depends on M2; B03.5 supplies primitives to B04. Frontend mapping: FR-03/T03, T046–T055; saved models T05; T04 history restoration.

- [ ] **B03.1 — Add chat/message/idempotency schema.** Extend SQLAlchemy tables and Alembic revisions for owner-bound chats, ordered messages, version fields, client-message IDs, and idempotency records. Reserve nullable run relationships until B04 migrations complete them. Acceptance: FKs/uniqueness/indexes and forward upgrade verified on PostgreSQL; no upstream database/schema import; owner filters are explicit.
- [ ] **B03.2 — Implement list, create, and metadata read.** Add `api/routers/chats.py`, `services/chats.py`, repositories, and DTOs for `listChats/createChat/getChat`. Support title-only substring search, query-bound opaque cursors, recent ordering, limits 30/max 100, `no-store`, and owner-only 404. Acceptance: more than 30 chats, tied timestamps, literal `%`/`_`, malformed/foreign/query-mismatched cursors, two-user isolation, and restart persistence pass.
- [ ] **B03.3 — Implement saved-model updates and message pages.** Implement `updateChatModel/listMessages` with chat locks/expected versions, approved model validation, active-run prohibition, latest/older page ordering, and exact null/watermark fields. Acceptance: stale model/version rejection, empty pages, more than 50 messages, ascending sequences, saved selection after restart, and no writable owner/history/title fields.
- [ ] **B03.4 — Implement scoped idempotency storage and replay.** Create a shared idempotency repository/service for chat creation and later turns. Store canonical body hash and immutable original response/status, retain at least 24 hours, and serialize concurrent keys. Acceptance: lost creation acknowledgment returns the same chat; changed body returns IDEMPOTENCY_CONFLICT; keys cannot leak between owners/resources; cleanup does not remove a still-needed in-flight reservation.
- [ ] **B03.5 — Verify persistence and prepare turn repositories.** Add PostgreSQL concurrency/restart tests, server-authorized history/context reads, sequence allocation, deterministic first-user title logic capped at 80 characters, and transactional rollback tests. Record `docs/evidence/B03.md`. Acceptance: no partial records after rollback; backend read responses validate against the snapshot. Turn submission remains unimplemented until B04's atomic acceptance is ready.

## 6. M4 — B04 durable single-turn execution

Target backend label: `0.1.0-dev.5`. Depends on M3 and adapter B02.2; actual inference evidence B02.3 required for live promotion. Frontend mapping: FR-04/T04, T065–T083.

- [ ] **B04.1 — Add run/job/event state and transaction constraints.** Create `domain/run_state.py`, run/job/event tables, migrations, and the partial unique active-run index. Fix chat-then-run lock order, worker lease/fencing policy, deadline origin, and contract-compatible safe failure codes. Acceptance: invalid transitions, competing terminal commits, duplicate events/messages, and simultaneous active runs are prevented by transactions/constraints.
- [ ] **B04.2 — Implement POST /chats/{chat_id}/messages.** Create `services/turns.py`; validate exact input, body size/nonblank content, stored/exact model, expected version, authorized context budget, and idempotency ordering. Atomically persist messages/run/job/chat update/original acknowledgment before 202. Acceptance: lost response and concurrent unchanged retries return the identical accepted result, including after terminal completion; changed body/version/active run and over-context cases produce correct safe errors with no partial turn.
- [ ] **B04.3 — Implement durable claiming and turn execution.** Create `worker/main.py`, `dispatcher.py`, `execute_turn.py`, and transactional event writers. Claim queued jobs using leases; verify fencing epoch on every write; assemble stored context; translate provider deltas and terminal output. Acceptance: independent API/worker processes, duplicate delivery, two workers, provider failure, and stale-worker writes cannot create duplicate accepted/committed turns.
- [ ] **B04.4 — Implement status and cancellation.** Add `getRun/cancelRun` in `api/routers/runs.py`; preserve response wrappers, safe owner 404, repeated 202 cancel, durable cancellation intent, provider cleanup, and single terminal arbitration. Acceptance: queued/running/already-terminal cancellation, completion races, full/partial persistence, chat-version/active-slot updates; browser disconnect never cancels a run.
- [ ] **B04.5 — Reconcile deadlines, process loss, and orphan jobs.** Create `worker/reconcile.py`. Enforce 120 seconds from acceptance including queue wait; reclaim unstarted work, fence old leases, fail interrupted running work without automatic regeneration, and recover cancelling/orphaned runs. Acceptance: kill API after acceptance, kill worker before/during provider streaming, lose acknowledgment/lease/notification, restart, and verify one durable terminal result or safely queued work; RUN_TIMEOUT for deadline exhaustion.
- [ ] **B04.6 — Record execution evidence.** Add real-process/PostgreSQL fault/concurrency tests and `docs/evidence/B04.md`. Acceptance: one accepted user/assistant pair per turn; no duplicate commit; partial text retains failed/cancelled status; actual inference path and measured queue/first-token/cancellation behavior distinguished from test adapters. B04 is incomplete without its restart/race evidence.

## 7. M5 — B05 persisted SSE, replay, and recovery

Target backend label: `0.1.0-dev.6`. Depends on M4. Frontend mapping: FR-04/T04 recovery and T06/T07 stream/durability gates.

- [ ] **B05.1 — Implement atomic event/materialized-state invariants.** Complete `services/events.py` and event DTOs for all six types. Persist content/status/run sequence/message watermark atomically for text and non-text events. Acceptance: injected transaction failure exposes neither event nor materialized update; contiguous sequences, identical ID/type envelope, full-content replacement, and exactly one terminal event validate against schemas.
- [ ] **B05.2 — Implement GET /runs/{run_id}/events.** Stream ordered committed rows in bounded batches with fetch-compatible SSE, correct headers, unbuffered edge intent, 15-second comments, live catch-up, and terminal closure. Acceptance: a write between replay and live observation is delivered; multiple/slow/disconnected readers cannot block inference or hold a DB transaction/connection indefinitely.
- [ ] **B05.3 — Implement replay cursors and retention.** Validate `after` and Last-Event-ID agreement, negative/future/malformed cursors, retained floor, and EVENTS_EXPIRED. Retain active events and at least 24 hours after terminal state; keep message/run snapshots after cleanup. Acceptance: late subscriber/reconnect/replay expiry recover exact text using the message watermark; no duplicate append or skipped committed content.
- [ ] **B05.4 — Revalidate subscribers and session expiry.** Check session/revocation/owner access at least every 15 seconds; close unauthorized readers without cancelling accepted work or renewing idle expiry. Acceptance: foreign stream denied before headers, revoked/expired session closed, reconnect gets 401/404 as appropriate, new user cannot observe old user streams.
- [ ] **B05.5 — Verify frontend recovery against the real BFF.** Add HTTP SSE/PostgreSQL integration tests and `docs/evidence/B05.md`; exercise snapshot hydration, arbitrary UTF-8/frame boundaries, clean EOF without terminal signal, partial failure, navigation/refresh, cancel, and API/worker restart. Acceptance: frontend recovers without a new generation; local proxy evidence is recorded separately from HTTPS-edge acceptance.

## 8. M6 — Integration and joint v0.1.0 release candidate

Target backend label: `0.1.0-rc.1`, followed by `0.1.0` only after release. Depends on all B00–B05 acceptance and live prerequisites. Frontend mapping: T06/T07, detailed T089/T090/T093 live gates. Owning the backend does not authorize editing reviewer-owned frontend release markers.

- [ ] **I01 — Validate same-origin HTTPS and hosting.** Coordinate the chosen platform host/edge configuration, API-before-SPA routing, frontend `200.html` deep links, cookies, trusted proxies, no-store, JSON API 404, no stream buffering, and heartbeat/idle lifetimes. Acceptance: browser evidence through actual staging edge, not only a direct localhost connection; record owner/config revision without secrets.
- [ ] **I02 — Run the frontend live acceptance and complete missing journeys.** Use its existing `npm run test:live` and `npm run test:live:e2e` with configured HTTPS origin/two throwaway users and explicit test-write authorization. Add backend evidence for restart, timeout, replay expiry, cross-user cancel/events, and races beyond the small existing smoke suites. Acceptance: all five capabilities and B01–B05 pass; frontend T089/T090/T093 receive real evidence through the frontend owner's workflow.
- [ ] **I03 — Establish operational limits and release checks.** Measure queue wait/time to first token separately, set concurrency/rate/resource capacities, verify redacted observability and backup/restore strategy, test clean upgrade/compatible rollback, and finish dependency/container review. Acceptance: recorded versions, no critical auth/data-loss/duplicate-run/false-completion defect, compatible DB/API/worker builds, bounded shutdown/reconciliation.
- [ ] **I04 — Prepare and verify the release artifact.** Complete [Release](Release.md) and [release evidence](templates/RELEASE_EVIDENCE.md) with actual artifacts/results, frontend/BFF/contract/model revisions, migration and rollback plan, limitations, and responsible owners. Acceptance: reviewable immutable candidate; deployment/tagging is a separate action within the user's release scope; v0.1.0 issued only after authorized rollout and smoke evidence.

## 9. Deferred work matched to the frontend

These remain unchecked and do not block v0.1. The frontend calls v0.2 work candidates; it does not assign a release number to the RAG increment. Do not promise them as committed releases.

| Frontend ID | Backend counterpart | Gate before implementation |
| --- | --- | --- |
| F01 | Rename/delete/archive endpoints and retention/cleanup | Product deletion/retention decision and schema review |
| F02 | Agent activity/run details and stable public events | Runtime choice and event/privacy contract |
| F03 | Version-bound approvals, checkpoints, expiry, resume | Durable approval semantics and replay/permission tests |
| F04 | Settings/auth expansion | Directory/security/product requirements |
| F05 | Branching/sharing/folders/comparison | Separate data/access and concurrency design |
| R01 | Corpus/parser/embedding/index/access/evaluation decisions | Frontend RAG_DESIGN and an explicit ADR |
| R02 | Scoped uploads, immutable versions, ingestion, cleanup | Storage/parser/quotas/ACL policy |
| R03 | Permission-filtered retrieval, budgets, provenance | R01/R02 plus index/evaluation baseline |
| R04 | Validated citation/source and selection contracts | Coordinated HTTP/event/frontend schema change |
| R05 | Retrieval/citation/security evaluation | Versioned labeled dataset and measured thresholds |

## 10. Definition of done

A task is complete only when its acceptance is observed, meaningful required checks pass, and evidence is recorded. Preserve failures and prerequisites honestly. Static schema checks do not prove transactions, leases, authorization, or durability. Local deterministic tests do not prove deployed inference or HTTPS routing. The joint release is complete only when the backend and existing frontend pass the release requirements together.
