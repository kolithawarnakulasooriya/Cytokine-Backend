# Browser HTTP Contract Implementation Notes

Base path: `/api/v1`, same application origin, UTF-8 JSON, included opaque session cookie. Source: [the unchanged executable agreement](../../../contracts/frontend/openapi.yaml). Exact requests, allowed status/code variants, required nulls, UUID/date-time formats, and response schemas come from it; this document records implementation obligations.

| Method / relative path | Operation | Success | Planned router / source task |
| --- | --- | --- | --- |
| GET `/auth/csrf` | getCsrf | 200 CsrfResponse | auth / B01.2 |
| POST `/auth/login` | login | 200 SessionView | auth / B01.2 |
| GET `/auth/session` | getSession | 200 SessionView | auth / B01.2 |
| POST `/auth/logout` | logout | 204, empty body | auth / B01.2 |
| GET `/models` | listModels | 200 ModelCatalog | models / B02.1 |
| GET `/chats` | listChats | 200 ChatPage | chats / B03.2 |
| POST `/chats` | createChat | 201 Chat | chats / B03.2, B03.4 |
| GET `/chats/{chat_id}` | getChat | 200 Chat | chats / B03.2 |
| PATCH `/chats/{chat_id}` | updateChatModel | 200 Chat | chats / B03.3 |
| GET `/chats/{chat_id}/messages` | listMessages | 200 MessagePage | chats / B03.3 |
| POST `/chats/{chat_id}/messages` | submitTurn | 202 AcceptedTurn | chats / B04.2 |
| GET `/runs/{run_id}` | getRun | 200 RunResponse `{run}` | runs / B04.4 |
| GET `/runs/{run_id}/events` | streamRunEvents | 200 SSE | runs / B05.2 |
| POST `/runs/{run_id}/cancel` | cancelRun | 202 RunResponse `{run}` | runs / B04.4 |

## Auth and common boundary

Implement exact paths without accidental slash redirect aliases. Every private result/error is no-store and carries a safe request ID. Unknown API paths return the agreed JSON error envelope, not a SPA fallback or exception trace. Operational health endpoints remain separate from this inventory.

Origin/CSRF checks apply to browser mutations according to session lifecycle. Pre-login CSRF can create an anonymous context and must preserve an existing valid authenticated context. Login rotates/revokes the prior context before Set-Cookie; username/password are not an upstream email/token login contract. GET session returns identity/expiry/CSRF but not a bearer credential. Logout accepts `{}`, revokes storage, expires the same cookie name/path, and returns no JSON or whitespace body. Absent/expired context is the documented origin-validated exception.

Authorization uses server identity and owner-filtered queries. Resolve foreign chat/run/message/cancel/events as the same 404 as missing. Revalidate user activity/auth-version/session expiry and current model grants. Catalog filtering never exposes private provider configuration or newly discovered unapproved IDs.

Pydantic models use strict field types and forbid extra request fields. Keep explicit nulls in response DTOs. Translate all framework request/HTTP exceptions to `ApiError`; never expose ValidationError inputs, passwords, provider responses, or stack traces. Use existing operation-specific status/code variants from OpenAPI. Do not invent 415/custom auth codes merely because the framework makes them convenient; review any uncovered protocol error variant in B00.1 before adoption.

## Creation, update, and turn semantics

- Create uses `Idempotency-Key` and `{model_id}`. Return original 201 Chat on unchanged scoped replay. Chat creation is separate from first-turn acceptance; if creation succeeded but later turn validation fails, do not fabricate a turn or lose the replay identity.
- List uses defaults/maxima 30/100, trimmed title-only q up to 100 chars, owner/query-bound opaque continuation, recent activity and ID tie-breaker. Messages use latest 50/max 100 and immediately older continuation, ascending sequence within each page.
- PATCH accepts only model ID and expected version. Current approved model access/availability and active-run/version checks govern new updates; older assistant model IDs do not change. No rename/delete/owner/history mutation is introduced.
- Turn uses the original key, client UUID, exact content/model, and expected version. Authenticate/authorize before replay; unchanged accepted replay precedes current availability/version/active-run checks. Hash the complete validated request, including expected version. A changed body conflicts even if most fields match.
- New acceptance validates nonblank/max-32,000-character content, model/saved selection, stored context budget, and user capacity. One transaction saves user/assistant/run/job/chat update/original result before 202. Rollback saves none of the accepted pair.
- Proposed reuse of a client-message UUID under another key returns existing 409 `IDEMPOTENCY_CONFLICT`, with no second turn. This semantic proposal requires B00.1 review; do not modify the copied schemas or claim agreement before that review.
- Run status and repeated Stop use `{run}`, never a bare snapshot. Stop records intent and returns 202 for nonterminal or already-terminal state. It adds no seventh event type. Browser disconnect performs no cancellation mutation.

## Error translation after acceptance

Before acceptance, preserve documented HTTP error/status semantics and drafts. After 202, provider/timeout/cancel results are durable run/assistant state and events, not a second HTTP result for the accepted POST. Use existing RunError vocabulary: `RUN_TIMEOUT` for elapsed acceptance deadline; `INFERENCE_UNAVAILABLE` for provider unavailability; a safe `SERVICE_UNAVAILABLE` for interrupted internal execution/guard failure when no more specific existing code applies. Final code/message mapping is reviewed in B04.1. No error includes raw provider content.

Verification: validate every actual HTTP payload against the root schemas, exact headers/status/bodyless semantics, scope denials, unchanged original replays, conflict ordering, restarted persistence, and the frontend real-mode journey. Static examples do not establish the service's behavior.
