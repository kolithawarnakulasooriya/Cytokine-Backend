# Data Model: Compatible Cytokine Backend

Status: Phase 1 design, 2026-12-06; no tables or migrations exist yet. This model implements the [specification](spec.md) under [research decisions](research.md). User scope is one organization with private per-user resources. Local credentials and explicit model grants are provisional design profiles requiring the B00.1 reviews identified in research.

## Shared conventions

- PostgreSQL is the correctness store. Use opaque server-generated UUID string identifiers internally/publicly; clients must not depend on their shape. Only `client_message_id` has a client-supplied UUID requirement.
- Times are timezone-aware `timestamptz`; serialize public times as ISO 8601 UTC strings. Acceptance, lease, expiry, and deadline comparisons use authoritative DB time; recheck `clock_timestamp()` after acquiring locks. Use bounded transactions and statement/lock timeouts.
- Use `bigint` for counters/versions; wire sequences must remain safe JSON integers accepted by the frontend. Increment event counters transactionally under row locks, never with nontransactional sequence allocation.
- IDs/ownership/relationship fields are immutable through browser mutations. All resource reads constrain owner; no public owner field is added. Membership in the one organization grants no access to another user's work.
- Public DTOs are explicit mappings, not ORM serialization. Preserve every required null, exact response wrapper, role, status, and event shape from [the contract](contracts/README.md).
- Preserve accepted content exactly. Validate representability and Unicode/length boundaries before acceptance; never strip invalid characters silently. B00.1/B00.3 must agree safe boundary handling consistent with the original contract and existing validation envelope.

## 1. Users and local credentials

### `users`

| Field | Type / rule |
| --- | --- |
| `id` | Opaque primary key |
| `username`, `normalized_username` | Text; normalization profile reviewed in B00.1; normalized value globally unique within this single-organization service |
| `display_name` | Text; public display metadata |
| `active` | Boolean; inactive identities cannot authenticate or retain protected access |
| `auth_version` | Nonnegative integer; increment to invalidate all user sessions after credential/privilege revocation |
| `created_at`, `updated_at` | UTC times |

### `credentials` — conditional local-account profile

| Field | Type / rule |
| --- | --- |
| `user_id` | PK/FK to users; one local credential per identity |
| `password_hash` | Established Argon2id encoded hash including algorithm parameters; never plaintext |
| `changed_at` | UTC time; credential change revokes prior authentication context |

No browser account-creation route. Operator provisioning uses secure input, verifies normalized uniqueness, and records no password in arguments/logs/evidence. Password hashing runs outside event-loop/DB locks with bounded concurrency. A later approved directory profile would replace local credentials behind the verifier; schema/provider migration is an explicit decision, not silently implemented alongside this profile.

**Relationships:** user → sessions/chats/model grants. Ownership changes, sharing, tenant membership, public profiles, password recovery, and user deletion workflows are outside v0.1.

## 2. Sessions

### `sessions`

| Field | Type / rule |
| --- | --- |
| `id` | Internal primary key, never the browser authentication secret |
| `secret_digest` | Unique byte digest of a random 256-bit opaque cookie token |
| `user_id` | Nullable FK; null denotes anonymous pre-login context |
| `auth_version` | User auth version captured at authentication; null for anonymous |
| `csrf_nonce`, `csrf_key_id` | Random context nonce and server key identifier; actual synchronizer token derived using server-held key and presented opaque cookie |
| `created_at`, `last_qualifying_activity_at` | UTC times |
| `idle_expires_at`, `absolute_expires_at` | Enforced independently; effective expiry is their minimum |
| `revoked_at` | Nullable UTC time |

Index unique digest and expiry/user lookup. Session state derives from revocation, account state/auth version, and DB expiry rather than a browser flag. Anonymous context has a proposed 10-minute absolute lifetime. Authenticated context has idle 30 minutes and absolute eight hours. Context/CSRF probes preserve a valid authenticated session.

Login commits revocation of old context and creation of a fresh authenticated context before returning its cookie/view. Logout revokes before expiring the matching cookie; absent/expired context is safe after Origin validation, while a valid context requires CSRF. Successful authenticated create/model-change/turn/Stop can renew idle expiry, capped by the absolute expiry. Reads/watchdogs/heartbeats never renew it. Concurrent logout and renewal serialize on the session row so revoked sessions cannot be revived.

Before acknowledging a mutation, recheck its session validity in the bounded mutation transaction. If session-row locking is needed, obtain it before idempotency/admission/resource locks; no resource transaction may later acquire it in reverse order. Expiry/revocation prevents new access, while previously accepted work remains server-owned and may continue.

## 3. Models and permissions

### `models`

| Field | Type / rule |
| --- | --- |
| `id` | Exact approved public model ID; distinct from display name |
| `name`, `provider_label` | Browser-safe text |
| `enabled`, `available` | Server policy and observed operational eligibility |
| `context_window` | Nullable positive integer; never guessed |
| `chat_capable`, `streaming_capable` | Booleans |
| `provider_route_key`, `served_model_id` | Internal configured adapter lookup/actual served alias; not arbitrary browser URLs |
| `budget_policy`, `policy_revision` | Verified context/output/tokenizer/counting configuration and immutable revision used for accepted turns |
| `catalog_observed_at`, `updated_at` | UTC times |

Secrets remain in server configuration/secret storage, not catalog JSON. A removed model is disabled/tombstoned rather than cascading away historical model IDs. Discovery refresh cannot authorize new models by itself. Selection/default filtering uses current grants and availability; generation requires a usable verified budget policy even when public context metadata is null.

### `user_model_grants`

Composite PK `(user_id, model_id)` with FKs, grant/revoke time or active flag. Proposed default is deny without an explicit active grant. Model defaults are configured server-side and intersected with the current user's permitted available catalog; otherwise public default is null. Review this permission policy in B00.1/B02.1; there is no new public administration route.

## 4. Chats

### `chats`

| Field | Type / rule |
| --- | --- |
| `id`, `owner_id` | PK and immutable user FK; unique `(id, owner_id)` supports owner-consistent references |
| `title` | Text, maximum 80 characters; initially New chat, deterministically updated from first accepted user text |
| `model_id` | Saved selected exact model ID; referenced catalog identity retained if unavailable |
| `version` | Positive bigint starting at 1 |
| `active_run_id` | Nullable pointer to a run belonging to this chat |
| `next_message_sequence` | Positive bigint for allocating the next accepted pair under chat lock |
| `created_at`, `updated_at` | UTC times used for recent ordering |

Index `(owner_id, updated_at DESC, id DESC)`. Title substring matching escapes wildcard characters and remains owner-scoped. A signed opaque continuation binds format version, owner, normalized query, and last `(updated_at,id)`; signing secrets never come from a browser. Changes can move rows between pages, so the frontend's deduplication/refetch rules remain necessary.

Model update locks the chat, validates ownership/model/grant/expected version, rejects active work, and increments version once. Turn acceptance increments once; terminal result increments once; token events do not increment chat version. Same-model PATCH handling must match the established frontend mock/contract semantics rather than infer a no-op silently.

## 5. Messages

### `messages`

| Field | Type / rule |
| --- | --- |
| `id`, `chat_id` | PK and chat FK; unique `(chat_id,id)` for same-chat references |
| `sequence` | Positive bigint, unique within chat |
| `role` | Exactly user or assistant in public v0.1 |
| `content` | Preserved text; input up to 32,000 characters; assistant output subject to bounded service/frame policy |
| `status` | User: complete; assistant: pending/streaming/complete/failed/cancelled |
| `client_message_id` | UUID on user, null on assistant; partial unique `(chat_id, client_message_id)` for non-null values |
| `model_id`, `run_id` | Both null for user; non-null pinned values for assistant |
| `last_event_seq` | Null on user; nonnegative assistant recovery watermark, initially zero |
| `created_at`, `updated_at` | UTC times |

CHECK constraints enforce role-specific null/status rules. An assistant belongs to exactly one run and a run to exactly one assistant; unique assistant `run_id` plus same-chat references enforce the relation. Insert IDs up front and use deferred circular FKs where needed rather than removing integrity checks. An assistant pending/streaming snapshot contains exactly the events through its own watermark.

Messages are read latest/older with default 50/max 100, ascending sequence within a page. Message continuation is owner/chat-bound and opaque. System prompts and policy remain internal context, not browser-editable messages.

## 6. Runs

### `runs`

| Field | Type / rule |
| --- | --- |
| `id`, `chat_id`, `owner_id` | PK, chat FK, derived owner for scoped queries/admission; composite FK matches chat ownership |
| `user_message_id`, `assistant_message_id` | Same-chat message links; one assistant/run relationship |
| `model_id`, `model_policy_revision` | Pinned exact model and approved server policy reference |
| `status` | queued/running/cancelling/completed/failed/cancelled |
| `accepted_at`, `deadline_at` | Deadline fixed to accepted time +120 seconds; neither retry nor claim changes it |
| `execution_started_at` | Nullable; set with running/start event before any provider request |
| `last_event_seq` | Nonnegative transactional counter, initially zero |
| `min_resume_after_seq` | Nonnegative retention floor, initially zero; never greater than last event seq |
| `cancel_requested_at`, `terminal_at` | Nullable UTC times |
| `error_code`, `error_message` | Safe RunError fields iff failed; null otherwise |
| `created_at`, `updated_at` | UTC times |

Partial unique `runs(chat_id)` WHERE status IN queued/running/cancelling enforces one active generation. Index owner/nonterminal lookup for shared user admission and status/deadline for reconciliation. `chats.active_run_id` references `(chat_id,id)` to prevent foreign-chat pointers; assign nullable pointers within the accepted-turn transaction.

Public snapshots use the existing Run shape and `{run}` wrapper where required. Internal acceptance/start/deadline/owner/job/error-translation metadata does not expand public responses.

```mermaid
stateDiagram-v2
    [*] --> queued
    queued --> running: fenced start committed before provider call
    queued --> cancelling: Stop intent
    running --> cancelling: Stop intent
    queued --> failed: deadline or unrecoverable setup
    running --> failed: deadline or lost execution authority
    running --> completed: authoritative final output
    cancelling --> cancelled: cancellation wins
    cancelling --> completed: completion wins arbitration
    cancelling --> failed: deadline/failure wins
    completed --> [*]
    failed --> [*]
    cancelled --> [*]
```

No state leaves terminal. The shared arbitration service rechecks current state, DB deadline, cancellation and worker epoch. If deadline already expired, completion cannot win using stale pre-lock time. Failure/timeout and cancellation preserve partial content; completion writes full content and the ordered completion pair. Terminal commit clears active pointer, increments chat version, resolves job responsibility, and advances message/run watermarks with its event.

## 7. Durable job responsibility

### `run_jobs`

| Field | Type / rule |
| --- | --- |
| `run_id` | PK/FK, one durable dispatch intent per run, inserted with acceptance |
| `state` | ready/executing/resolved; internal, not a public run vocabulary |
| `available_at` | Earliest candidate time; initial value accepted time |
| `lease_owner`, `lease_epoch`, `lease_expires_at` | Canonical lease/authority tuple; no second independently mutable lease copy on the run |
| `claim_count`, `last_claimed_at` | Bounded diagnostic counters/times; not automatic regeneration authorization |
| `resolved_at`, `updated_at` | UTC times |

Index unresolved work by availability. Logical run lease metadata described in Architecture is represented canonically here and joined during fenced writes; duplicating independently mutable fields on both tables is avoided.

Claim performs a bounded non-locking candidate scan, then locks **chat → run → job**, using skip-locked/bounded waits and rechecking state/lease/deadline. It commits job authority plus running/start marker/event together before external I/O. A queued cancelling candidate takes cancellation-only terminalization instead. Renewal and every write require the same owner/epoch and live lease. Reconciliation invalidates authority before failing expired running work; old processors cannot resurrect it.

New-turn admission uses a per-user transaction advisory gate before the chat and counts nonterminal owned runs; this serializes additions across chats/API replicas. Terminal removal can only reduce that count and does not need to acquire the admission gate later in its lock order. Advisory keys are a stable server-derived coordination value, never an authorization mechanism. Shared user limits and worker process execution slots are separate controls.

## 8. Idempotency

### `idempotency_records`

| Field | Type / rule |
| --- | --- |
| `owner_id`, `scope_key`, `key` | Composite unique key; every component non-null; create scope uses a deterministic sentinel, turn scope includes chat ID |
| `request_hash` | Hash of canonical validated request including expected version and exact content; excludes transient CSRF/cookie material |
| `http_status`, `response_json` | Original immutable 201/202 acknowledgment; not dynamically reserialized from current entities |
| `chat_id`, `run_id` | Internal relation for authorization/retention where applicable |
| `created_at`, `retain_until` | At least 24 hours from acceptance; keep longer if associated work remains active |

Reserve and fill the record inside the same transaction as acceptance. No separately committed empty reservation. A uniqueness conflict waits for the winner, then a subsequent statement reads its committed original response. Replay authenticates/authorizes first but precedes current availability/version/active-run checks. Changed body conflicts. Proposed new-key reuse of the same client UUID conflicts with existing vocabulary, gated by B00.1 review.

Cleanup never deletes active-work records or unexpired results. Reusing a key after its guaranteed retention window is not promised to replay; client-message uniqueness continues preventing an accidental duplicate within a chat.

## 9. Committed event log

### `run_events`

Composite PK `(run_id,seq)`; run FK; exact event type/payload, encoded frame byte length, and committed creation time. Types are the six existing variants only. Payload includes no secret/provider/internal ownership fields. Allocate `runs.last_event_seq+1` under run lock, append the event, materialize message/run state and message watermark together, then commit. Rollback leaves no gap.

Completion may allocate two consecutive numbers in one transaction. Cancellation intent itself creates no invented public event. Use 64 KiB delta-frame budget and split safely before allocation when required; ensure final full-content event plus JSON/frame overhead fits the frontend's 1 MiB ceiling. Current planned assistant-content ceiling is 128 KiB UTF-8; exceeding limits is failure with preserved prior text, not truncated success.

A replay read loads a batch limited by both 100 rows and 1 MiB encoded frame bytes into DTOs, then closes the DB session before network output. Select using stored sizes so the byte bound applies before loading unbounded payloads. Snapshot reads obtain content/status/watermark from the same message row/version. Do not substitute a separately fetched newer run watermark.

## 10. Subscriber/replay leases

### `event_subscriptions`

| Field | Type / rule |
| --- | --- |
| `id`, `run_id`, `owner_id`, `session_id` | Internal subscriber identity and authorized relations |
| `after_seq`, `last_sent_seq` | Nonnegative recovery position; diagnostic/protection state, not browser acknowledgment of rendering |
| `created_at`, `expires_at` | Short lease, proposed 30 seconds renewed every five seconds while authorized and able to progress |

Preflight obtains a per-owner stream-admission gate before locking the run, counts unexpired subscriptions across API replicas, and registers only within the shared quota after authorization/cursor checks. Cleanup locks the same run, checks terminal retention and live subscriptions, then atomically advances the floor and deletes eligible event prefixes. Cleanup never acquires the admission gate after its run lock. A lease protects paged terminal replay after successful preflight. If the lease lapses, an observer must stop/re-preflight before further replay; it must not silently skip rows. Cleanup never prunes active-run events.

If deleted events end at N, `min_resume_after_seq=N`; `after < N` is expired, `after == N` remains valid, and `after > last_event_seq` is invalid. A client already at the final sequence can observe a drained terminal stream even after prefix cleanup. Session revocation/expiry closes observation and lease renewal without cancelling generation. Expired subscription records also permit shared stream-quota recovery after an API process crash.

## 11. Shared login throttles

### `login_throttle_buckets`

Composite key `(kind, subject_digest, window_start)`; count and expires time. Subject is a server-HMAC pseudonym of normalized username or trusted network identity. Atomic updates implement reviewed windows/limits across API replicas; expiry bounds storage. Do not reveal which subject caused a rejection. Rate-limit failures use existing envelope/Retry-After. Proposed development policy and production tuning gates are in research; no permanent account-lockout feature is added.

## Transaction and migration verification

1. Auth/session lock, if needed, precedes idempotency reservation and new-turn admission gate. Resource lock order is chat → run → job; event/subscription metadata follows run ownership locks. No job/event path later acquires a chat in reverse order.
2. No network I/O or stream yield occurs under DB locks/session. Provider, password work, and stream watchdogs own separate bounded resources.
3. Acceptance transaction covers both messages, run/job, chat version/title/active pointer, and original retry response. Terminal covers final state, active-slot release, version, job and events.
4. Alembic revisions add identity/session, catalog/grants, chats/messages/idempotency, then run/job/event/subscriber constraints in dependency order. Circular FKs are added explicitly as deferred constraints. This is an ordering plan, not migration code.
5. Upgrade from empty and intermediate revisions on disposable PostgreSQL; verify constraints, rollback of failed acceptance, unchanged replay after completion, conflicting claims, late epoch writes, lock-wait deadline crossings, event-number rollback, retention-cleanup races, and session revocation under blocked network output.
6. Rehearse compatible additive upgrades/rollback without dropping accepted records. Backups/retention/recovery objectives and credential-specific provisioning require the recorded external/product gates before live promotion.
