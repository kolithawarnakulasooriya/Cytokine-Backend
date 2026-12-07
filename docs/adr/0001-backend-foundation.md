# ADR 0001: Contract-compatible Python BFF with a durable worker

Date: 2026-12-05. Status: proposed implementation baseline; no runtime/deployment approval implied.

## Context

The existing Cytokine frontend expects a narrow cookie/CSRF `/api/v1` contract with persisted chats, idempotent accepted turns, one active run per chat, and recoverable ordered events. Open WebUI is the requested Python backend reference, but its browser routes/authentication and large application surface differ. An inference gateway alone cannot supply sessions, ownership, transactionally accepted work, or event recovery.

## Decision

Build an independent FastAPI/Pydantic package with thin routers, application services, SQLAlchemy/PostgreSQL persistence, and an allowlisted provider adapter. Run API and generation worker as separate process roles from one codebase. Use PostgreSQL durable job rows, short leases/fencing, ordered events, and reconciliation initially. Allow a later managed queue adapter while retaining database acceptance/claim semantics.

Keep the frontend contract unchanged unless coordinated review resolves a documented gap. Use the Open WebUI checkout for patterns and provider knowledge; record provenance before source reuse. Deliver B00 → B01 → B02 → B03 → B04 → B05 and integrate through the existing frontend. Do not add future RAG/tools/approval product features to v0.1.

## Alternatives considered

| Alternative | Assessment |
| --- | --- |
| Whole upstream fork plus compatibility facade | Reuses breadth but still needs the new accepted-run/idempotency/event invariants and carries broad dependencies, auth/config surfaces, migration history, branding/provenance work |
| Direct browser-to-vLLM/gateway | Does not provide required sessions, owned history, durable execution, or safe server-only credentials |
| API process BackgroundTasks only | Simple prototype but accepted work cannot rely on a process handle across restart |
| Cloud Tasks as mandatory first step | Matches a future platform direction but introduces an unverified external prerequisite; a DB-backed local worker can establish the same public contract first |

## Consequences

The team implements focused auth/chat/run/event services instead of gaining all upstream features. PostgreSQL and a worker become required for meaningful acceptance. Database transactions and fencing prevent duplicate committed turns; exactly-once provider compute is not promised. Interrupted running generations fail durably with partial text; explicit user retry can create a new run. Managed transport, actual identity/tenant policy, provider route, hosting, capacities, and operational ownership remain tracked decisions.

Revisit this ADR if approved requirements mandate reusing upstream source wholesale, an existing identity/runtime service, shared multi-tenant resources, resumable inference, or a different deployed queue. Any revision must preserve the browser contract or include a coordinated compatibility plan.
