# Backend Integration Decisions

Status: architecture baseline, 2026-12-05. `Back-End/` is the requested application BFF project. The request establishes this repository's purpose; it does not establish a deployed endpoint, organizational owner, or frontend contract approval. [ADR 0001](adr/0001-backend-foundation.md) records the foundation decision.

| ID / area | Current local design or observation | Status / required follow-up | Owner role / task |
| --- | --- | --- | --- |
| D01 BFF location | This `Back-End/` directory supplies the application backend; vLLM is an inference dependency | Repository selected by request; named maintainer/live endpoint not recorded | Backend maintainer / B00.1 |
| D02 Contract | Preserve frontend `0.1.0-provisional.1`, 14 routes/six events, exact snapshot and SHA lock | Local snapshot complete; joint review/conformance pending | Backend + frontend / B00.1 |
| D03 Backend approach | Small independent FastAPI package informed by Open WebUI; API and worker roles | Health-only local API foundation implemented; browser operations and worker pending | Backend / B00.2 |
| D04 Python/dependencies | Standard CPython 3.14.10; minimal compatible graph in uv.lock | Clean locked install, strict checks and advisory scan passed locally; Linux/production CI run unobserved | Backend / B00.2 |
| D05 Database | PostgreSQL locally and for correctness tests; Cloud SQL is the frontend architecture's production direction | Actual production service/version/credentials/backup owner unverified | Platform + backend / B00.2, I03 |
| D06 Accounts | Provisioned users, no public signup; propose operator CLI and Argon2id | Real identity directory/provisioner/owner unknown; no users created | Identity + backend / B01.1 |
| D07 Username normalization | Trim; propose NFC plus casefold and unique normalized field; password unchanged | Must confirm directory compatibility before provisioning | Identity + frontend / B00.1 |
| D08 Ownership/tenancy | v0.1 serves one organization with private per-user chats; organization membership grants no access to another user's work; multi-organization workflows excluded | Scope confirmed by the user's 2026-12-06 [spec clarification](../specs/001-deliver-compatible-backend/spec.md#clarifications); two-user live ownership evidence remains required | Product/identity + backend / B00.1, I02 |
| D09 Session policy | Opaque DB-backed context, CSRF rotation; 30-minute idle/eight-hour absolute | Implements frontend defaults; HTTPS inspection pending | Backend + platform / B01, I01 |
| D10 Origins/hosting | Relative `/api/v1`, one HTTPS origin; API routing before `200.html` fallback | Static host, trusted proxy, real allowed origins and edge owner unknown | Platform + frontend / I01 |
| D11 Inference | Server-only allowlisted OpenAI-compatible adapter to private vLLM or configured gateway | Actual endpoint, authentication, aliases, limits, streaming/cancel behavior unverified; illustrative `qwen3-coder` is not adopted as a live fact | Inference/platform / B02.3 |
| D12 Durable transport | PostgreSQL jobs/outbox and leased worker initially; Cloud Tasks optional adapter | Local design selected; managed transport/resources not confirmed | Backend + platform / B04 |
| D13 Run timeout/retry | 120 seconds from acceptance; reclaim queued jobs; interrupted running jobs fail durably without regeneration | Confirm capacity against actual inference; choose interruption error from existing contract vocabulary | Backend + inference / B04.1, I03 |
| D14 Client-message collisions | Unique `(chat_id, client_message_id)` provides a second duplicate guard | Different idempotency key with same UUID has no fully specified response; agree exact contract-compatible behavior | Backend + frontend / B00.1 |
| D15 Retention | Idempotency at least 24h; active events plus at least 24h after terminal | Session/idempotency/event cleanup design required; chat/transcript/backups retention policy unconfirmed; no deletion feature enabled | Product/platform + backend / B03.4, B05.3, I03 |
| D16 Limits/telemetry | Shared login throttling, bounded streams/context/concurrency; content-free metrics | Numeric rates, capacities, alert thresholds and production SLOs require measurements | Backend/platform / B01.4, I03 |
| D17 Release | Joint frontend/backend v0.1.0 with compatible migration/rollback | Artifact pipeline, named release owner and deployment scope unconfirmed; no release performed | Release/platform + frontend/backend / I04 |

Roles are responsibilities to assign, not claims that a person or team accepted ownership. Required external unknowns block live promotion. They do not block designing/testing isolated local components.

## Configuration contract

[.env.example](../.env.example) documents implemented server settings validated by
[config.py](../src/cytokine_backend/config.py). The loader reads only this project's
`.env` and explicit environment values. DB URL, independent signing keys and exact
origins are required; production rejects insecure cookie/test modes and an unsafe
DB role. Worker/stream/login bounds are validated ahead of their enforcement
tasks. Empty provider/model settings permit foundation readiness only, with no
generation route/fallback. Actual generation requires verified model budgets in
B02. Never load the frontend's `.env.local` or print secret settings during startup.

The frontend already owns these names; do not redefine them as public backend/browser secrets:

| Name | Consumer / role |
| --- | --- |
| `CYTOKINE_BFF_ORIGIN` | Frontend development-server-only proxy target; `npm run dev` |
| `CYTOKINE_LIVE_ORIGIN` | Frontend live tests; full HTTPS application origin |
| `CYTOKINE_LIVE_USERNAME`, `CYTOKINE_LIVE_PASSWORD` | First throwaway live account, supplied by authorized operator |
| `CYTOKINE_LIVE_SECOND_USERNAME`, `CYTOKINE_LIVE_SECOND_PASSWORD` | Second throwaway live account for denial tests |
| `CYTOKINE_LIVE_ALLOW_TEST_WRITES` | Explicit test-environment guard, `yes` only for authorized throwaway-account writes |

Provider endpoint roles and model IDs may appear in restricted operational configuration. Keys/session values/passwords are never placed in docs, build manifests, browser bundles, or source-controlled environment files.

## Decision updates

### Implementation entry audit — 2026-12-06 (T001)

The root snapshot remains authoritative: 219 files, 14 operations, six events,
194 schema cases and 18 unexecuted scenario definitions. The source comparison
passed against the read-only frontend. Single-organization/private-user scope
remains confirmed; no local account or directory answer was inferred from it.

Unresolved entry gates: T029 account source plus normalization, T048 proposed
explicit model grants, and T082 different-key/client-message collision semantics.
Actual inference route, aliases, budgets and cancellation behavior remain B02.3;
HTTPS edge, production database/backup/retention/capacity and named release owners
remain I01–I04. These do not block T002–T028 local foundation work. The account
source question was presented while this independent work continues; no answer
has been recorded. No contract acknowledgment or release approval is implied.

For each resolved row, record the date, actual decision/owner, supporting evidence, affected tasks/contract, and whether it changes the baseline. Add a focused ADR for changes to identity/tenancy, persistence, transport, or public API behavior. A task completion or passing fixture check does not resolve a human ownership/approval question automatically.
