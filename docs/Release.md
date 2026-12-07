# Cytokine Backend Release Guide

Status: documentation baseline, 2026-12-05. **No backend version has been implemented, tagged, deployed, or released.** Target joint release is the frontend's **v0.1.0**. Its current local source is `0.1.0-dev.0`, and its contract is `0.1.0-provisional.1`; neither is a live backend release.

## 1. Incremental delivery matched to the frontend

The following backend prerelease labels organize implementation. They do not invent additional frontend releases or change the frontend's release checklist.

| Milestone / proposed backend label | Delivered behavior | Backend tasks | Frontend acceptance unblocked |
| --- | --- | --- | --- |
| Documentation baseline / unversioned | Architecture, agent guidance, traceability, pinned contracts | Current documentation work | Planning only; no live feature |
| M0 / `0.1.0-dev.1` | Python/DB/test foundation and contract harness | B00.1–B00.3 | T00/B00 agreement and T01 connection groundwork |
| M1 / `0.1.0-dev.2` | Provisioned username sessions, CSRF, throttling | B01.1–B01.5 | T02 / FR-02 local API integration |
| M2 / `0.1.0-dev.3` | Authorized model catalog and private adapter | B02.1–B02.3 | T05 / FR-05 catalog; actual model evidence |
| M3 / `0.1.0-dev.4` | Persisted owned chats, model updates, history pages | B03.1–B03.5 | T03 / FR-03; saved model/history |
| M4 / `0.1.0-dev.5` | Atomic turns, durable worker, status/cancellation | B04.1–B04.6 | T04 / FR-04 execution groundwork |
| M5 / `0.1.0-dev.6` | Persisted SSE and snapshot/replay recovery | B05.1–B05.5 | T04/T06 recovery against the BFF |
| M6 / `0.1.0-rc.1` | Five capabilities verified through actual HTTPS/inference | I01–I04, all B00–B05 | T06/T07; detailed T089/T090/T093 |
| Joint `0.1.0` | Approved candidate rolled out with smoke/rollback evidence | Release checklist below | Frontend v0.1.0 live requirements |

An intermediate backend is not the five-capability release. Before M4, do not fake accepted turns; before M5, do not claim recoverable streaming. Test adapters are labeled test evidence and never a production fallback. All milestones remain pending until their tasks pass.

v0.2 candidates match frontend F01–F05. Future RAG matches R01–R05 and has no committed release number. Uploads, tools, approvals, sharing, model comparison, and account recovery stay outside v0.1.

## 2. Compatibility and identities

Record API and worker build IDs, Python/lockfile/container identity, DB engine/migration revision, frontend commit/static artifact, contract version/hash, model catalog/served alias configuration, edge revision, and environment. Use immutable artifacts; never include keys, passwords, session/CSRF values, raw prompts, or transcripts in the manifest.

The copied contract is provisional. Actual backend/frontend review acknowledgments are a release prerequisite; an automated check cannot grant them. Preserve compatible `/api/v1` behavior during the supported rollout/rollback window. Changes to required fields, nullability, statuses, session semantics, idempotency, event sequencing, or cancellation need coordinated review and scenario evidence. See [contract workflow](../contracts/README.md).

## 3. Required candidate gates

These are release-owned checklist markers. They remain open until actual evidence is reviewed; documentation creation does not approve them.

- [ ] **Scope and ownership:** B00–B05 and I01–I03 in [Tasks](Tasks.md) satisfy acceptance; directory/provisioning, tenant scope, origin/host, inference, platform, and rollback owners are recorded. Required provisional decisions are settled.
- [ ] **Repeatability:** clean locked Python install, API/worker startup, PostgreSQL migrations, test isolation, and clean frontend build run using recorded versions. Required checks fail on absent tests or configuration.
- [ ] **Contract:** 14 operations/six event variants conform to the shared reviewed baseline; fixture verdicts, generated-client checks, compatibility review, and actual response validation pass.
- [ ] **Auth and permissions:** username login, session/CSRF rotation, generic failures, shared throttling, idle/absolute expiry, logout/revocation, two-user resource and model denial pass. Production cookies are inspected over HTTPS; script-readable auth/storage is absent.
- [ ] **Persistence:** chats/messages/models survive process restart; owner-bound pagination/title search/version conflicts work; uncertain creation/submission retries return original acknowledgments.
- [ ] **Durable execution:** transactional dispatch, duplicate-delivery protection, leases/fencing, API/worker process death, orphan recovery, queue-inclusive deadline, cancellation/completion races, and partial-output terminal status pass on PostgreSQL with separate processes.
- [ ] **Streaming:** all events/materialized state/watermarks commit atomically; late observation, disconnect/reconnect, navigation/refresh, replay expiry, terminal EOF, session revocation, and catch-up race tests pass without duplicate/missing text or another generation.
- [ ] **Live inference:** exact actual served model IDs, access, context/token budget, stream/cancel/error behavior, queue wait, and time to first token are recorded. A deterministic provider test does not satisfy this gate.
- [ ] **HTTPS edge:** API routing precedes SPA fallback; deep links work; API errors stay JSON; private responses are no-store; SSE is unbuffered with usable heartbeat/connection timeouts and no inappropriate stream compression.
- [ ] **Joint frontend:** existing live HTTP/browser checks and additional restart/race journeys pass for all five capabilities; frontend owners record detailed T089/T090/T093 evidence and required accessibility/browser/build checks.
- [ ] **Operations:** safe structured logs/metrics, capacities, health/readiness, graceful shutdown, retention cleanup, alerts, backups, migration rehearsal, and compatible rollback evidence are recorded. Resolve applicable exploitable dependency/container findings.
- [ ] **Candidate record:** immutable artifacts, checks/results, limitations, migration/rollback plan, actual owners, and reviewed release notes are complete using [the evidence template](templates/RELEASE_EVIDENCE.md).

Session/authorization failure, accepted-turn loss, duplicate committed turns, unbounded stuck runs, private-data leakage, and falsely completed output block promotion. Numeric production latency/capacity SLOs are established from the actual deployment; frontend render targets are not backend inference SLOs.

## 4. Checks and evidence

Available during documentation work:

```bash
python3 scripts/check_contract_snapshot.py
python3 scripts/check_docs.py
```

B00.2 must implement the locked install, lint/format/type, pytest unit/contract/PostgreSQL integration, migration, and restart commands in [TESTING](TESTING.md) before those commands become release gates with observed output. Do not cite proposed commands as successful checks.

Use the existing frontend commands from its own directory, with its recorded toolchain:

```bash
npm run contracts:check
npm run contracts:check-generated
npm run contracts:compat
npm run test:live
npm run test:live:e2e
```

Live tests require an actual staging HTTPS origin, two provisioned throwaway accounts, and `CYTOKINE_LIVE_ALLOW_TEST_WRITES=yes`. Configuration alone is not authorization. Execute writes only within an authorized test environment; the documentation task has not run live tests. Existing live suites are smoke coverage; [TESTING](TESTING.md) lists additional backend durability/race obligations.

## 5. Rollout and rollback procedure

1. Build immutable API/worker and frontend artifacts; capture contract, lockfile, model, migration, and edge revisions. Validate them together in staging, including process-death and rollback exercises.
2. Rehearse an additive schema upgrade against a representative backup. Preserve compatibility for the previous supported API/worker builds and retained session/event/idempotency rows. Never drop data as an automatic rollback step.
3. Apply the migration once through the chosen release job. Deploy compatible worker and API builds in the order established by their schema/lease compatibility evidence. Drain old workers: stop new claims, finish within the grace period or relinquish/fail with fencing and reconciliation. An old worker cannot commit after losing its lease.
4. Validate auth, owned history, accepted turn, stream replay, and cancellation before promoting the frontend build requiring the new BFF behavior. Verify HTTPS, cookies, no-store, deep links, and stream behavior at the edge.
5. Observe auth/request failures, oldest queued work, queue time, first-token latency, deadlines, cancellations, stream disconnects, and duplicate/terminal-conflict signals. Smoke-test with the designated throwaway account and capture redacted results.
6. For a regression, select the last compatible immutable artifacts. Roll the frontend back independently only when supported by the running BFF contract. Roll API/worker together when their behavior changed, maintaining fencing and migration compatibility; prefer a corrective forward migration over destructive downgrade.
7. Repeat login, saved chat/model/history, generation/Stop/replay, and two-user denial after rollback. Record the actual outcome and remaining risk. Tag/announce `0.1.0` only when an authorized rollout and smoke verification have occurred.

The hosting pipeline, Cloud Tasks selection, backup service, and actual infrastructure resources remain decisions; this guide does not prescribe or execute cloud deployment commands.

## 6. Current evidence

[Documentation baseline evidence](evidence/documentation-baseline.md) records only the source review, copied-contract integrity, local schema baseline check, and documentation verification performed for this task. It does not complete the candidate checklist. Frontend local evidence remains in its own `specs/001-initialize-frontend/validation/`; its release approval markers have not been changed.

Local foundation update, 2026-12-06: [B00 evidence](evidence/B00.md) records T001–T028, 445 passing local tests and the prepared CI definition. Full M0 agreement, worker/browser features and every release approval remain open. No remote CI, staging or deployment has been performed.
