# Backend Verification Plan

Status: local foundation checks implemented, 2026-12-06; feature/live verification below remains planned. [Foundation evidence](evidence/B00.md) records observed results. [Release](Release.md) requires actual feature/service evidence before promotion.

Available now: `uv run --locked pytest tests -m 'not live'`, Ruff, strict mypy,
194 static schema verdicts plus DTO checks, guarded PostgreSQL migration/rollback,
health/error HTTP tests and a separate API startup/shutdown process check. See
[development](development.md) for setup. The 18 scenario definitions remain
unobserved; no auth, generation, worker crash/replay or live HTTPS test has passed.
No arbitrary coverage percentage substitutes for the explicit behavioral tests.

## 1. Layers and limits

| Layer | What it establishes | What it cannot establish |
| --- | --- | --- |
| Documentation/snapshot scripts | Local links, pinned bytes, fixture/reference inventory, traceability | Schema verdicts, HTTP behavior, live access, inference, durability |
| JSON Schema/DTO contract suite | All 194 positive/negative fixture verdicts, wire response/event validation, 14-route shape coverage | Transaction ordering, account permissions, accepted-restart semantics |
| Unit tests | State transitions, budgets, key hashing, cursor validation, settings, controlled provider decoding | Cross-process/database concurrency or HTTPS routing |
| PostgreSQL HTTP integration | Auth/session/CSRF/owner policy, exact routes/errors, persistence, idempotency, event materialization | Real provider aliases, production proxy buffering |
| Separate API/worker fault suite | Process death, job claims/fencing, deadlines, duplicate dispatch, replay/terminal races | Production infrastructure unless run there |
| Actual inference adapter tests | Deployed discovery/aliases/context/stream/cancel behavior | Browser cookie/edge semantics |
| Frontend through staging HTTPS | Five-capability compatibility, cookies, deep links, streams and user journeys at actual edge | Full restart/race coverage unless explicitly added |

Use PostgreSQL for locking/uniqueness/concurrency acceptance. SQLite or in-memory stores can support isolated tests but are not substitutes. Use disposable DBs, throwaway users, isolated schemas/resources per run, and deterministic fake time for unit deadlines; at least one real-process restart test is required.

## 2. Required scenario coverage

The 18 scenario IDs are preserved in [baseline metadata](../contracts/frontend/baseline.json). Their fixtures are descriptions with unobserved results; implement HTTP/DB tests for their effects rather than merely parsing the JSON.

| Scenario ID | Required backend assertion | Task |
| --- | --- | --- |
| `login_rotation` | New session/CSRF, old context unusable; correct cookie flags | B01.2/B01.5 |
| `invalid_credentials` | Generic safe failure and no account disclosure | B01.4 |
| `csrf_rejection` | Missing/forged/stale token cannot mutate | B01.3 |
| `origin_rejection` | Missing/foreign Origin rejected on browser mutations | B01.3 |
| `session_expiry` | Idle/absolute/revoked contexts denied; read/heartbeat no renewal | B01.3/B05.4 |
| `logout_unconfirmed` | Lost logout response reconciles to server revocation; retries safe | B01.5 |
| `foreign_resource` | Second user gets same 404 for chat/messages/run/events/cancel | B03/B04/B05 |
| `forbidden_model` | Catalog filtering and submission/update rejection; no provider call | B02/B03/B04 |
| `stale_chat_version` | 409 and no partial records; exact saved model checked | B03.3/B04.2 |
| `idempotent_retry` | Original status/body and IDs despite lost response/current-state change | B03.4/B04.2 |
| `changed_body_conflict` | Same scoped key/different content rejected, original retained | B03.4/B04.2 |
| `concurrent_action` | Database permits one accepted nonterminal turn per chat | B04.1–B04.3 |
| `cancel_race` | Exactly one terminal outcome; partial status/version/active slot consistent | B04.4 |
| `snapshot_watermark` | Content/status and watermark atomic; hydration plus replay no duplicate text | B05.1/B05.3 |
| `replay_gap` | Event committed during replay/live handoff is eventually delivered | B05.2 |
| `replay_expired` | Correct 410/floor, recover using stored snapshot | B05.3 |
| `terminal_eof` | Closure without terminal event does not imply successful generation | B05.5 |
| `accepted_restart` | Accepted data survives API/worker death; safe queue recovery or durable failure, no duplicate commit | B04.5/B05.5 |

Additional required boundaries: concurrent identical idempotency keys, keys across owners/resources, replay after terminal completion, queue-inclusive timeout, worker lease loss/stale epoch, two simultaneous workers, model changes during active work, same client UUID under another key, pagination ties/query cursors, provider context overflow, event rollback injection, missing notification, slow readers, revocation during SSE, and upgrade/rollback compatibility.

An external provider may have started work before a crash; tests assert one accepted/committed turn, not an unsupported exactly-once inference claim. The first worker policy fails an interrupted running generation rather than silently regenerating.

## 3. Existing frontend integration

From `Front-End/`, the real development mode is `npm run dev` with `CYTOKINE_BFF_ORIGIN` set for the server-side proxy. The normal `test:e2e` suite uses the controlled demo; it does not become a real-backend test by running it beside this service.

Actual service commands are `npm run test:live` and `npm run test:live:e2e`. Required environment names: `CYTOKINE_LIVE_ORIGIN`, `CYTOKINE_LIVE_USERNAME`, `CYTOKINE_LIVE_PASSWORD`, `CYTOKINE_LIVE_SECOND_USERNAME`, `CYTOKINE_LIVE_SECOND_PASSWORD`, and `CYTOKINE_LIVE_ALLOW_TEST_WRITES=yes`. Use a real HTTPS application origin and provisioned throwaway accounts only within authorized test scope. Do not print values or put them in command history/docs.

The existing [live HTTP suite](../../Front-End/tests/integration/live-bff.test.ts) covers auth/CSRF, models, foreign reads, idempotent turn acknowledgment, and cancellation request. The [live browser smoke](../../Front-End/tests/e2e/live-release.spec.ts) covers login/cookies, stream observation, saved refresh, and logout. They are useful entry checks; they do not prove restart recovery, timeout, expired replay, terminal races, or all cross-user mutations. Add backend evidence for those before reporting frontend T089/T090/T093 ready.

## 4. Evidence and thresholds

Record only observed results using [task evidence](templates/TASK_EVIDENCE.md). Include commit/artifact, exact command, test environment, DB/provider/edge role, result, limitations, and task mapping. Preserve no-tests/configuration failures as failures, not passes or silently skipped live tests.

Critical auth/ownership/atomicity/idempotency/replay/restart behaviors must pass explicitly. Select any backend coverage threshold in B00.2 based on the implemented modules; no arbitrary percentage substitutes for these tests. The frontend's existing 80% statement/branch gate remains its own API/stream/state requirement.

Measure queue wait and first-token latency separately; record model, load, context length, limits, and environment. Frontend pending/render latency targets are not inference latency promises. Evidence must distinguish unit doubles, local PostgreSQL, actual private inference, and staging HTTPS.
