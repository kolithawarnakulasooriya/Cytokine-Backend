# Research: Compatible Cytokine Backend

Date: 2026-12-06. Input: [specification](spec.md), constitution 1.0.0, the existing architecture/roadmap, and the pinned frontend agreement. Research is read-only source/documentation review. No application dependency graph, database, provider, worker, or deployment was installed or tested.

## Research disposition

All design questions have a concrete baseline or a bounded interface/entry gate below. This does not resolve external ownership, actual provider configuration, or unanswered product choices. The user confirmed **one organization with private per-user conversations**, then requested planning while the account-source clarification was unanswered. Local accounts remain the pre-existing **provisional design profile**, not an accepted answer. Directory integration would require revisiting the affected auth design before B01 implementation; it does not prevent independent foundation/contract work. No second clarification answer is recorded.

| Research item | Disposition | Consequence |
| --- | --- | --- |
| Runtime/framework compatibility | Python 3.14, Pydantic v2, minimal compatible locked package | B00.2 resolves/pins/installs and verifies exact versions |
| Identity source | Existing local-account profile used provisionally behind a narrow credential verifier | Product/directory decision remains B00.1/B01 entry gate |
| Ownership/model policy | One organization, private owners; explicit server-side model grants proposed | No tenant tables/selector or public administration surface |
| Durable dispatch | PostgreSQL jobs, common lock order, fenced execution-start commit | No broker required to establish local durability |
| Event/replay correctness | Transactional counters, materialized watermarks, short replay leases | No process-local pub/sub correctness dependency |
| Runtime bounds | Explicit development limits and bounded clients/readers | Production capacity and SLOs require I03 measurements |
| Public/internal contracts | Reuse immutable public baseline; document internal operations separately | No new public endpoint/event/error vocabulary |
| Production dependencies | Parameters and evidence gates, not guessed resource names | Actual inference/hosting/backup/release remain live gates |

## R01 — Minimal supported Python stack

**Decision:** Target standard CPython 3.14, Pydantic v2, FastAPI/Uvicorn, SQLAlchemy async with psycopg, Alembic, pooled HTTPX, established Argon2id tooling, and a uv-managed lock. Use pytest/AnyIO, mypy, Ruff, JSON Schema 2020-12 validation, and registered local schema references. Avoid adding an OpenAI SDK, broker, retrieval libraries, or the upstream dependency tree for one text turn.

**Rationale:** Current package metadata supports the target; exact integration compatibility must still be verified by a clean resolved installation. FastAPI should constrain Starlette rather than independent incompatible pins. Python 3.14 requires Pydantic v2; do not use v1 compatibility models. One async session belongs to one concurrent task.

**Alternatives considered:** Copying upstream requirements/Python bounds; Pydantic v1; SQLite durability acceptance; both asyncpg and psycopg; broad framework extras. These add incompatibility or unnecessary breadth without satisfying another requirement.

Candidate metadata observed on 2026-12-06, **not a lock or installed graph**:

| Package | Observed candidate | Source |
| --- | --- | --- |
| FastAPI / Pydantic / settings | 0.165.2 / 2.14.4 / 2.16.4 | [FastAPI](https://pypi.org/project/fastapi/), [Pydantic](https://pypi.org/project/pydantic/), [settings](https://pypi.org/project/pydantic-settings/) |
| Uvicorn / HTTPX | 0.55.0 / 0.29.0 | [Uvicorn](https://pypi.org/project/uvicorn/), [HTTPX](https://pypi.org/project/httpx/) |
| SQLAlchemy / psycopg / Alembic | 2.1.10 / 3.3.9 / 1.20.1 | [SQLAlchemy](https://pypi.org/project/SQLAlchemy/), [psycopg](https://pypi.org/project/psycopg/), [Alembic](https://pypi.org/project/alembic/) |
| Argon2 / AnyIO | 25.1.0 / 4.16.0 | [argon2-cffi](https://pypi.org/project/argon2-cffi/), [AnyIO](https://pypi.org/project/anyio/) |
| pytest / jsonschema | 9.2.0 / 4.26.0 | [pytest](https://pypi.org/project/pytest/), [jsonschema](https://pypi.org/project/jsonschema/) |
| uv / Ruff / mypy | 0.13.13 / 0.17.6 / 2.4.1 | [uv](https://pypi.org/project/uv/), [Ruff](https://pypi.org/project/ruff/), [mypy](https://pypi.org/project/mypy/) |

Classifiers/wheels are metadata, not evidence that the combination passes the application suite. Pin the CPython patch, dependency graph, PostgreSQL image/digest, and Linux target in B00.2; retain install/advisory evidence. PostgreSQL 17 is the design/test-major candidate; confirm the actual production major and align integration tests before promotion. The schema uses established PostgreSQL features rather than new-major-only features.

Read-only research-agent environment observations: Python 3.14.4 from a Miniconda executable, uv 0.13.7, Docker CLI 29.8.2, Compose v5.5.1; no psql executable found. No Docker daemon readiness was checked. These tools are not selected deployment versions; prefer a verified standard/uv-managed CPython environment over silently adopting the current interpreter.

Sources: [FastAPI version guidance](https://fastapi.tiangolo.com/deployment/versions/), [Pydantic v2 migration](https://fastapi.tiangolo.com/how-to/migrate-from-pydantic-v1-to-pydantic-v2/), [SQLAlchemy async](https://docs.sqlalchemy.org/en/21/orm/extensions/asyncio.html), [psycopg installation](https://www.psycopg.org/psycopg3/docs/basic/install.html), [uv locking](https://docs.astral.sh/uv/concepts/projects/sync/). Use `--locked`; `--frozen` does not replace lock-freshness verification.

## R02 — Provisional credentials and protected server sessions

**Decision:** Plan a local `users`/`credentials` profile plus operator provisioning, with credential verification behind one internal interface. Do not implement a directory adapter, claim directory approval, or infer the unanswered clarification. Username normalization is trim, NFC, then casefold with global normalized uniqueness within the single organization, pending B00.1 directory-policy review. Passwords remain exact. Store an established Argon2id hash; bound/offload password work and use dummy verification for unknown users.

**Rationale:** This is the already documented initial design, and the local credential-specific table can be separated from user/session identity. A future approved directory uses the same opaque user identity/session contract while replacing credential verification; directory matching/migration must be designed explicitly before adoption.

**Alternatives considered:** Silently assuming a company directory; interpreting the earlier A answer as acceptance of local passwords; public signup; browser bearer/JWT auth. None is authorized by the actual clarification history or current public contract.

Session secrets use 256-bit random opaque tokens; persist only a SHA-256 lookup digest. A per-session nonce and shared server-held CSRF key can derive a stable context-bound synchronizer token from the presented session secret. Rotate the session secret/nonce after login, return CSRF only through authorized contract responses, and use constant-time validation. Shared secret keys need explicit configuration/rotation policy. Do not log raw tokens or complete validation inputs. Session rotation/revocation and the first authenticated response commit together.

Use the exact production cookie and 30-minute idle/eight-hour absolute policy already specified. Anonymous context lifetime is a proposed 10 minutes. Only successful authenticated mutations renew idle time; probe/stream/watchdog activity never does. Origin comparison trusts configured origins/proxies only. Validate protected mutations before work; absent/expired logout retains the documented exception.

Sources: [OWASP session management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html), [synchronizer token pattern](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html#synchronizer-token-pattern), [Argon2 resource considerations](https://argon2-cffi.readthedocs.io/en/stable/howto.html). Benchmark hashing cost/concurrency rather than treating a library default as measured container capacity.

## R03 — Models, context, and public DTOs

**Decision:** Propose explicit operator-managed user/model grants, denied by default, over an approved catalog. Preserve removed/unavailable saved model IDs as metadata/tombstones; do not silently replace them. Return a server default only if granted and available. Keep provider routes, keys, tokenizer artifacts, and output budgets server-only.

**Rationale:** This gives a concrete permission boundary without a new admin UI. The account/model-policy review remains B00.1/B02.1; this design choice is not a claim that a product owner approved a particular catalog.

**Alternatives considered:** Every signed-in user sees every discovered provider model; browser-chosen URLs/history/system policy; guessed context windows; silent output/history truncation. These violate the intended permission and server-context boundaries.

Context is built from authorized stored messages with server policy. A model needs a verified counting/tokenizer policy and explicit output reserve before turns can run. The adapter exposes context validation/counting independently of stream transport; the actual service may supply a verified counting operation or a pinned matching tokenizer artifact. Catalog context may be null, but absence of a usable server budget policy keeps that model unavailable for generation. B02.3 verifies the actual method and limits; no guessed served alias is selected here.

Pydantic request models forbid unknown fields and use strict scalars to avoid accepting booleans as integer versions or coercing text. Responses preserve required nulls and UTC date-time strings. Validate outgoing payloads and fixture verdicts against the original local schema graph, with explicit format checking. Reject unrepresentable input before acceptance using the existing safe validation envelope; never silently sanitize accepted content. Review boundary/Unicode semantics with B00.1/B00.3 rather than weakening the copied schemas.

Sources: [Pydantic strict validation](https://docs.pydantic.dev/latest/concepts/strict_mode/), [jsonschema format/reference validation](https://python-jsonschema.readthedocs.io/en/stable/validate/), and the [pinned frontend schemas](../../contracts/frontend/schemas/chats.schema.json).

## R04 — PostgreSQL acceptance, replay, and job authority

**Decision:** Persist accepted state and the original acknowledgment in one PostgreSQL transaction. Idempotency scope is a non-null operation/resource string, including a create-chat sentinel; uniqueness cannot depend on a nullable resource column. Hash canonical validated request data including exact content, model, client UUID, and expected version. Reserve the key inside the acceptance transaction; rollback removes it. On contention, read the winning committed result in a subsequent READ COMMITTED statement, before current model/version/active-run checks.

**Rationale:** A successful retry must replay the original queued acknowledgment even if the run later finishes or model availability changes. Separate committed reservations can strand actions; nullable uniqueness can admit duplicate creations.

**Alternatives considered:** Process locks; regenerate keys on retry; replay freshly serialized mutable state; provider retries as idempotency; separately committed in-progress reservations. They cannot satisfy the same stable-acknowledgment guarantee.

For a reused client-message UUID under a different key, the proposed policy is safe 409 `IDEMPOTENCY_CONFLICT` without a second turn, including identical content; the accepted key remains the recovery identity. This uses existing vocabulary but its semantic adoption remains B00.1 frontend/backend review, not an inferred user answer or a changed baseline.

New-turn admission serializes a per-owner capacity check before locking the chat. Resource transactions use **chat → run → job** order whenever those rows are required; a capacity gate, if needed, precedes the chat and is never acquired later in that transaction. Event-only updates can lock run then job but never acquire chat afterward. Claim uses a bounded non-locking candidate scan followed by ordered locks and predicate rechecks, avoiding job-first inversion.

Claiming a queued run commits `running`, execution-start time, epoch/lease, `run.started`, and assistant watermark **before provider I/O**. A crash after that marker fails conservatively, even if no provider request actually left. Duplicate deliveries cannot restart marked work. Lease renewal is fenced; all provider/event writes verify epoch, owner, unexpired lease, and acceptance deadline using database wall time after locks. Only queued unclaimed work can be retried automatically.

A partial unique nonterminal-run index protects each chat. Per-run event numbers are transactional counters under row locks, not PostgreSQL sequences. Terminal arbitration saves answer/run/chat/job state and terminal event together. Completion appends `message.completed` then `run.completed`; Stop intent adds no new event type. Queued cancellation remains eligible for cancellation-only cleanup without calling inference.

Sources: [PostgreSQL conflict handling](https://www.postgresql.org/docs/17/sql-insert.html), [statement visibility](https://www.postgresql.org/docs/17/transaction-iso.html), [row locking](https://www.postgresql.org/docs/17/explicit-locking.html), [SKIP LOCKED](https://www.postgresql.org/docs/17/sql-select.html), [partial indexes](https://www.postgresql.org/docs/17/indexes-partial.html), [database current-time functions](https://www.postgresql.org/docs/17/functions-datetime.html#FUNCTIONS-DATETIME-CURRENT). Use `clock_timestamp()` after waiting for locks; transaction-start `now()` is not an elapsed-deadline clock.

## R05 — Replay/live handoff and retention cleanup

**Decision:** SSE reads bounded committed rows with `seq > last_sent`; notifications are optional hints. Close every DB session before yielding or waiting. Validate authorization/cursors before headers, use independent bounded send/access watchdogs, and revalidate access at least every 15 seconds even when a reader is slow. Disconnect closes observation only.

**Rationale:** Polling a durable log eliminates pub/sub subscription gaps. Holding a request session through a stream can exhaust the DB pool and obstruct revocation checks.

**Alternatives considered:** Raw provider SSE passthrough, request-local queues, mandatory Redis pub/sub, or one long transaction per observer. They either lose recovery semantics or retain resources for the socket lifetime.

Store `min_resume_after_seq`: when events through N are removed, the floor becomes N; `after < N` expires, `after == N` remains valid. Delete prefixes and update the floor atomically only after terminal retention expires. Preserve final snapshots independently. Add short internal replay leases keyed to subscriber/run; cleanup respects live leases, while reader crashes expire them. Preflight registration and cleanup serialize on the run row so successful preflight cannot lose unread terminal rows during paged replay. Lease renewal never renews the user session. Revocation or blocked send stops renewal and closes the subscriber.

Sources: [SSE framing standard](https://html.spec.whatwg.org/multipage/server-sent-events.html), [ASGI disconnect behavior](https://asgi.readthedocs.io/en/latest/specs/www.html#disconnected-client-send-exception), [SQLAlchemy per-task sessions](https://docs.sqlalchemy.org/en/21/orm/extensions/asyncio.html#using-asyncsession-with-concurrent-tasks). Cytokine's persistence/replay guarantees are project requirements, not guarantees supplied by SSE itself.

## R06 — Concrete development bounds and operations

**Decision:** Use explicit, configurable development defaults: one execution slot per worker process; at most two nonterminal runs per user across replicas; 30-second worker leases renewed every five seconds; one-second job/reconciliation polling; replay lease 30 seconds renewed every five seconds; four streams per user, 64 per API process; batches of 100 events; 64 KiB maximum delta frame; 128 KiB UTF-8 assistant-content cap; hard maximum 1 MiB for every fully encoded SSE frame including its final full-content event; five-second stream-send timeout; access/heartbeat check no slower than 15 seconds. An oversized delta is split before committing contiguous events; output cap exhaustion becomes a safe durable failure rather than truncated success.

The frontend's [stream parser](../../../Front-End/src/lib/api/stream.ts) explicitly rejects frames above 1,048,576 bytes. The completion event contains full text and cannot simply be split like a delta. Check encoded JSON escaping and frame overhead before committing it; the conservative content cap leaves headroom for worst-case escaping. Bound a replay batch by both 100 rows and 1 MiB of encoded frames, using stored frame sizes to avoid an unbounded read. This is a compatibility limit observed in source, not a frontend modification.

**Rationale:** Bounded development behavior can be tested without claiming production throughput. Per-user admission and stream quotas need shared atomic enforcement; per-process bounds additionally protect local resources. Shared stream quota uses expiring replay/subscriber lease records and a per-owner stream-admission gate before run locking, so simultaneous subscriptions to different runs cannot bypass it. Tests must verify the configured limits across at least two API/worker roles.

**Alternatives considered:** Unlimited buffering/observers, one provider request per subscriber, or declaring performance targets before actual inference measurements. These create unbounded resource use or false readiness claims.

Initial login throttle proposal: five failed attempts per normalized account per 15 minutes, plus 20 per trusted client network identity per 15 minutes, with expiring shared counters, generic errors and Retry-After. These are development policies for B01.4 review/measurement, not user-approved production quotas. Do not add permanent lockout or user-visible account enumeration.

Database/schema/lease tests must run on PostgreSQL with independent roles. Actual inference and HTTPS edge tests are separate. Retention of transcript/backups, recovery objectives, production replicas/capacities, static host/edge, provider route/model policy, and named owners remain explicit I01–I04 release inputs. The design does not select unknown cloud resources or assume an endpoint is deployed.

## R07 — Evidence and remaining gates

**Decision:** Generate design artifacts and future commands only. Keep all roadmap checkboxes and release approvals open. Use the existing frontend snapshot rather than a new incompatible contract, and stop this workflow before generated execution tasks or runtime implementation.

**Rationale:** Planning can define mechanisms while accurately preserving missing operational evidence and unanswered product choices. Local architecture decisions are reviewable proposals, not invented signoff.

**Alternatives considered:** Waiting on every live resource before planning; claiming provisioned accounts/deployment from documentation; editing schema fixtures to fit a proposed design. These either block useful authorized work or violate evidence/compatibility rules.

| Gate | Required before | Status |
| --- | --- | --- |
| Account source and normalization | Credential-specific B01 implementation | Unanswered clarification; local profile provisional |
| Client-message collision and model-grant semantics | Affected B02/B04 behavior | Proposed above; B00.1 coordinated review pending |
| Exact resolved runtime/dependencies/image | Runtime foundation completion | B00.2 install/compatibility/advisory evidence pending |
| Actual provider/tokenizer/context/Stop limits | Live generation promotion | B02.3 actual-service evidence pending |
| Transcript/backups retention and recovery objectives | Operational promotion | Product/platform decisions and I03 rehearsal pending |
| Production origin, host, quotas, owners, release authorization | Joint candidate/release | I01–I04 actual evidence pending |

No unresolved implementation mechanism is hidden behind a placeholder. Affected product/live gates above remain binding and must not be reported as resolved by research.
