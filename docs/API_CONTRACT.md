# Backend Browser Contract

Status: implementation target, 2026-12-05. The executable frontend baseline is **`0.1.0-provisional.1`**. [Snapshot](../contracts/frontend/openapi.yaml), [schemas](../contracts/frontend/schemas/chats.schema.json), [fixture manifest](../contracts/frontend/examples/manifest.json), and [lock](../contracts/upstream-lock.json) are preserved byte-for-byte from frontend commit `65d9061f41e63b3de1c5b853aaac22f230bba6de`. Snapshot adoption is not backend conformance or cross-team approval.

Read the [frontend API prose](../../Front-End/docs/APIS.md) for behavior and [Architecture](../Architecture.md) for implementation. Use executable schemas for structural details and the prose for semantics that schemas cannot express. Some frontend prose still describes contract generation as future work; the executable artifacts now exist. Record and resolve discrepancies explicitly rather than inventing another contract.

## 1. Operations and implementation ownership

Paths are relative to **`/api/v1`**. All authenticated resources are owner-only for v0.1. Browser mutations use JSON, trusted Origin, and `X-CSRF-Token`; chat creation/submission also require `Idempotency-Key`.

| Method / path | Operation ID | Success body / status | Backend task |
| --- | --- | --- | --- |
| GET `/auth/csrf` | `getCsrf` | `{csrf_token}` / 200; may set anonymous context cookie | B01.2 |
| POST `/auth/login` | `login` | `SessionView` / 200; rotate session and CSRF | B01.2 |
| GET `/auth/session` | `getSession` | `SessionView` / 200 | B01.2 |
| POST `/auth/logout` | `logout` | No body / 204; revoke and expire cookie | B01.2 |
| GET `/models` | `listModels` | `{items, default_model_id}` / 200 | B02.1 |
| GET `/chats` | `listChats` | `{items, next_cursor}` / 200 | B03.2 |
| POST `/chats` | `createChat` | `Chat` / 201 | B03.2/B03.4 |
| GET `/chats/{chat_id}` | `getChat` | `Chat` / 200 | B03.2 |
| PATCH `/chats/{chat_id}` | `updateChatModel` | `Chat` / 200 | B03.3 |
| GET `/chats/{chat_id}/messages` | `listMessages` | `{items, next_before}` / 200 | B03.3 |
| POST `/chats/{chat_id}/messages` | `submitTurn` | `{chat, user_message, assistant_message, run}` / 202 | B04.2 |
| GET `/runs/{run_id}` | `getRun` | **`{run}`** / 200 | B04.4 |
| GET `/runs/{run_id}/events` | `streamRunEvents` | `text/event-stream` / 200 | B05.2 |
| POST `/runs/{run_id}/cancel` | `cancelRun` | **`{run}`** / 202, including already terminal | B04.4 |

Do not return a bare run for status/cancel. Do not expose Open WebUI's `/auths/signin`, `/chats/new`, `/api/models`, or `/api/chat/completions` to make the frontend work. Its typed client already consumes this table's Cytokine routes.

## 2. Shapes and validation

| Shape | Required behavior |
| --- | --- |
| SessionView | `user: {id, username, display_name}`, `csrf_token`, `idle_expires_at`, `absolute_expires_at`; no auth token |
| Model catalog | Exact opaque model IDs, names/provider labels, availability, nullable context window, chat/streaming capabilities; default null or available authorized ID |
| Chat | `id`, `title`, `model_id`, positive `version`, nullable `active_run_id`, UTC `created_at/updated_at`; no public owner field |
| User message | Stable ID/chat/sequence, `role=user`, accepted content, `status=complete`, client UUID; model/run/watermark null |
| Assistant message | `role=assistant`, pinned model/run IDs, nonnegative snapshot watermark; `pending/streaming/complete/failed/cancelled` |
| Run | Stable ID/chat/assistant/model, `queued/running/cancelling/completed/failed/cancelled`, last event seq, UTC times; error object only on failed status, otherwise null |

Creation accepts `{model_id}`. Model update accepts `{model_id, expected_version}`. Turn submission accepts `{client_message_id, content, model_id, expected_version}`. Cancel/logout accept `{}`. Reject unknown writable identity/history/provider fields according to the request schemas. Preserve exact nullable/required distinctions; omitting a required null field breaks the generated validators.

Title history: limit 30, maximum 100; `q` trimmed title substring, maximum 100 characters; sort `updated_at DESC, id DESC`; opaque query-scoped cursor. Message history: latest 50/max 100, ascending sequence within each page, opaque `before` for older messages. First user message sets a deterministic title capped at 80 characters.

Message content must contain non-whitespace text and stay within 32,000 characters; accepted content remains unchanged. Token/context limits are separate and return 422 CONTEXT_LIMIT without dropping old history. IDs are opaque strings; only `client_message_id` is specified as a client UUID. UTC timestamps follow date-time schema validation.

Error shape: `{error: {code, message, request_id, retryable}}`. Use the exact code/status combinations per operation in OpenAPI and the error schema. Translate FastAPI validation and HTTP errors into this envelope; do not return its default `detail` payload or raw provider error. Private JSON, errors, and SSE use no-store and a safe `X-Request-ID`. Rate limits include Retry-After.

## 3. Stateful guarantees

- Login uses provisioned **username**, preserves password bytes, and rotates opaque cookie/CSRF contexts. Cookie flags, expiry/renewal, Origin checks, and subscriber revocation follow Architecture. No browser Authorization header or token JSON is required.
- Every resource/model check uses server-derived identity. Foreign/missing resource is 404. Model access and availability are separate; exact run model ID matches the saved chat model when accepted.
- Chat creation and turn submission require scoped idempotency records for at least 24 hours. Same key/body returns the original status and original body, including after the run has moved on. Replays are resolved after authentication/ownership checks and before current version/active-run conflicts.
- Accepted turn persistence includes both messages, queued run, dispatch intent, chat update, and idempotency response in one commit. No second accepted run may overlap in a chat; another chat is independent subject to capacity policy.
- Chat versions increment on accepted user/model changes and terminal run updates, not tokens. Stale versions/models produce the agreed 409 behavior. Cancellation is an intent and then an authoritative terminal state; observer disconnect is separate.

Unspecified policy details, including same client-message UUID under a different key and username-directory normalization, remain tracked in [decisions](INTEGRATION_DECISIONS.md). They require a contract-compatible decision before implementation, not ad hoc new wire behavior.

## 4. Six event variants

All have `{run_id, seq, type}`. `seq` starts at 1 and is contiguous within the run; SSE `id` equals seq and `event` equals type.

| Type | Additional fields | Storage effect |
| --- | --- | --- |
| `run.started` | None | Run running; advance assistant watermark |
| `message.delta` | `message_id, delta` | Append committed text; advance watermark |
| `message.completed` | `message_id, content` | Persist full authoritative content/complete message |
| `run.completed` | `message_id, chat_version` | Terminal completion, clear active slot, final version |
| `run.failed` | `message_id, error: {code, message}` | Preserve partial content; terminal failed status |
| `run.cancelled` | `message_id, chat_version` | Preserve partial content; terminal cancelled status |

Each event commits with its materialized state and message watermark before readers see it. Exactly one terminal run event wins. Error request IDs/retry flags belong to the HTTP error envelope; the run event's error uses the smaller RunError schema.

`GET /events` accepts nonnegative `after` or Last-Event-ID; both must agree if supplied. Invalid/future cursor: 400 INVALID_EVENT_CURSOR. Expired retained cursor: 410 EVENTS_EXPIRED. Active events and at least 24 hours after termination are retained. Heartbeats/revalidation occur at least every 15 seconds. Terminal replay drains then closes.

A snapshot's content and watermark belong together. Hydration subscribes after the **message** watermark; using a newer separately read run watermark can lose text. EOF without terminal state is interrupted observation. Client reconnect/status polling must not trigger another generation. Pre-header failures use HTTP JSON; generation failure after headers uses a durable run.failed event.

## 5. Conformance evidence

The frontend baseline contains **194 schema cases and 18 scenario descriptions**. Negative schema examples deliberately contain invalid shapes and must be rejected. A scenario fixture has `observed: false`; its presence is not proof that the service passed the action. See [TESTING](TESTING.md) for actual transaction/security/restart tests and [contracts/README](../contracts/README.md) for snapshot verification/update rules.
