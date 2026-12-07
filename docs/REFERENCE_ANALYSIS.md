# Open WebUI Backend Reference Analysis

Inspected: 2026-12-05. Input: `/Users/kolithawarnakulasooriya/Projects/open-webui/backend`. Repository commit: **`0666e59d26a4d056e0bacee41742486badd71cf8`**; `git status --short` returned no changes. This describes the local checkout, not the latest upstream release or deployed Cytokine services.

Frontend input: `/Users/kolithawarnakulasooriya/Projects/Cytokine/Front-End/docs`, commit **`65d9061f41e63b3de1c5b853aaac22f230bba6de`**. Its English product/architecture/task/release/API/integration/contract/agent/RAG documents, executable schemas/fixtures, API clients, mock implementation, and live test boundaries were reviewed. Untracked Sinhala `.si.md` documents were observed and left untouched. The backend target directory was empty and had no Git repository.

## 1. Findings that shape this design

| Inspected source | Observed behavior / structure | Cytokine use and work required |
| --- | --- | --- |
| [main.py](../../../open-webui/backend/open_webui/main.py) | FastAPI app/lifespan, many routers, model/completion endpoints, Socket.IO mount, static app serving; 3,240 lines in inspected file | Adopt an app factory/lifespan/router separation; B00.2 creates a small API without bundled frontend/static app or broad feature startup |
| [routers/auths.py](../../../open-webui/backend/open_webui/routers/auths.py), [models/auths.py](../../../open-webui/backend/open_webui/models/auths.py) | `/signin` takes `SigninForm.email/password`; sign-in response family includes bearer token fields; LDAP/signup/MFA/admin/API-key/OAuth behaviors coexist | Implement B01's username-specific four-route contract and omit unrelated auth surfaces |
| [utils/auth.py](../../../open-webui/backend/open_webui/utils/auth.py) | Established Argon2/bcrypt verification helpers, JWT creation, bearer/cookie identity paths; session response sets a `token` cookie and includes token JSON | Learn password verification/offloading and identity dependency structure; replace browser authentication/session response semantics |
| [models/auth_sessions.py](../../../open-webui/backend/open_webui/models/auth_sessions.py) | Persistent renewable sessions with nullable user, refresh-token linkage, data, and epoch timestamps | Persistent sessions already exist upstream; Cytokine still needs opaque secret storage, exact CSRF rotation, idle/absolute deadlines, and its cookie contract |
| [internal/db.py](../../../open-webui/backend/open_webui/internal/db.py), [migrations](../../../open-webui/backend/open_webui/migrations) | SQLAlchemy sync/async infrastructure, SQLite/PostgreSQL configuration, async sessionmaker, migrations, JSON handling, compatibility code | Adopt short explicit async sessions and Alembic patterns; create a focused PostgreSQL schema, not the upstream migration history/configuration surface |
| [routers/chats.py](../../../open-webui/backend/open_webui/routers/chats.py), [models/chats.py](../../../open-webui/backend/open_webui/models/chats.py) | Large chat surface, access/sharing/search/folders/imports; `ChatForm` accepts a rich `chat: dict` | Keep server-owned narrow DTOs, owner-only title search, opaque cursors, expected versions, and no browser replacement history |
| [models/chat_messages.py](../../../open-webui/backend/open_webui/models/chat_messages.py) | Separate message table exists: parent links, JSON content/output, model ID, files/sources/meta/status/usage; integer timestamps | Do not characterize the reference as chat-JSON-only. Define Cytokine's linear sequence, typed role/status, nullable fields, run pinning, and atomic event watermark explicitly |
| [routers/openai.py](../../../open-webui/backend/open_webui/routers/openai.py), [utils/models.py](../../../open-webui/backend/open_webui/utils/models.py) | Provider catalog/filtering and pooled HTTP forwarding/stream response handling; broad OpenAI-compatible proxy routes | Reference model filtering, timeouts, pooled-client cleanup; B02 creates an allowlisted private adapter and browser-safe model catalog |
| [tasks.py](../../../open-webui/backend/open_webui/tasks.py) | `create_task` creates asyncio tasks in a process dictionary; Redis tracks IDs/TTL/commands and response snapshots; `stop_task` cancels handles/publishes stop | These mechanisms do not establish the required accepted-run transaction or persisted contiguous Cytokine event log. B04/B05 add jobs, leases/fencing, recovery, and authoritative terminal arbitration |
| [utils/middleware.py](../../../open-webui/backend/open_webui/utils/middleware.py), [socket/main.py](../../../open-webui/backend/open_webui/socket/main.py) | Large chat orchestration/middleware plus socket event infrastructure | Keep provider translation, durable execution, and public SSE in distinct modules. Do not duplicate transports for initial release |
| [retrieval](../../../open-webui/backend/open_webui/retrieval), [routers/knowledge.py](../../../open-webui/backend/open_webui/routers/knowledge.py) | Ingestion/retrieval/knowledge and many vector/search integrations are separate areas | Preserve future service/adapter boundaries only; defer frontend R01–R05 and avoid importing the RAG dependency tree |
| [requirements-slim.txt](../../../open-webui/backend/requirements-slim.txt), [pyproject.toml](../../../open-webui/pyproject.toml) | Even slim requirements include numerous AI/document/vector/media/LDAP/storage libraries; package declares Python `>=3.11,<3.13.0a1` | Independently select/lock a small supported Python stack. The proposed Python 3.14 target is a new project decision requiring dependency validation |

This was a targeted architecture/source review of relevant paths, not a complete audit of all upstream modules or a proof that no other upstream subsystem has durable features. The supplied checkout is sufficient for these mapping decisions; it was not installed, started, modified, or connected to Cytokine data.

## 2. Compatibility gaps to implement

| Existing frontend requires | Reference cannot be used unchanged because | Delivery |
| --- | --- | --- |
| `/auth/*`, username, HttpOnly opaque session, synchronizer CSRF | Routes/form/token responses differ | B01 |
| Authorized `/api/v1/models` shaped as `{items, default_model_id}` | Upstream catalog/proxy metadata differs | B02 |
| Owner-only chats, linear message pages, model version conflicts | Rich upstream chat forms/features are broader and differently shaped | B03 |
| Immutable idempotent creation/turn acknowledgment | Browser contract needs scoped replay before current-state conflicts | B03/B04 |
| Atomic accepted turn plus durable dispatch | Async task handles/Redis metadata alone do not provide this transaction | B04 |
| Durable cancel/deadline/terminal state with restart recovery | Task cancellation requires additional durable lifecycle/fencing | B04 |
| Six persisted events and message snapshot watermarks | Raw provider SSE/socket/snapshot paths do not supply the exact Cytokine event contract | B05 |
| Same-origin HTTPS SPA/BFF and no-store private responses | Frontend is an independent static app; edge/platform topology must be selected | I01 |

## 3. Adoption decision

Use the checkout as the architectural base for Python patterns and provider knowledge. Build the contract-compatible BFF as an independent small package. This avoids inheriting hundreds of unrelated routes, extensive configuration, old package Python bounds, and a second frontend/auth/event protocol. A compatibility facade over the whole upstream application would still need the new run/event/idempotency layer and would enlarge operations and upgrade scope.

No upstream Python source, assets, branding, or migration files have been copied by this task. The copied material is Cytokine frontend contract data only. [LICENSE](../../../open-webui/LICENSE), [LICENSE_NOTICE](../../../open-webui/LICENSE_NOTICE), and [LICENSE_HISTORY](../../../open-webui/LICENSE_HISTORY) were inspected/referenced for provenance: the checkout uses contribution-dependent terms, including branding conditions in its current license. Before later source reuse, record exact files/commits, applicable terms/notices, dependency impact, and the adaptation decision. Do not label the entire current checkout MIT or assume a rebrand is automatically permitted.

## 4. Frontend evidence and limits

The frontend already implements a mock-backed five-capability demo and generated validators. Its [integration decisions](../../Front-End/docs/INTEGRATION_DECISIONS.md) explicitly leave real BFF/accounts/models/durability/hosting unconfirmed. Its [live HTTP test](../../Front-End/tests/integration/live-bff.test.ts) checks two-user auth/CSRF/resource/model/idempotent-turn boundaries and cancel; [live browser smoke](../../Front-End/tests/e2e/live-release.spec.ts) checks HTTPS login, streamed output, refresh, and logout. They do not cover the full process-restart, replay-expiry, concurrency, and worker-fencing obligations.

Observed frontend command: `npm run contracts:check` passed and reported 14 operations, six events, 194 cases, 18 scenarios, baseline `0.1.0-provisional.1`. No live service test was run. The backend must implement and verify the missing behavior rather than treat mock evidence as service acceptance.
