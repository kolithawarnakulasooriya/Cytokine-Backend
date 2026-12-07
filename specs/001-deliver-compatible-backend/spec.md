# Feature Specification: Deliver the Compatible Cytokine Backend

**Feature Branch**: None created; no branch hook is configured and this directory is not a Git repository.

**Created**: 2026-12-06

**Status**: Draft — requirements review recorded separately; implementation and live acceptance pending.

**Input**: User description: "Read docs/Tasks.md, Specify all the tasks".

**Feature Directory**: `specs/001-deliver-compatible-backend`

**Source of scope**: All 31 implementation tasks in [the backend roadmap](../../docs/Tasks.md), aligned with the five existing frontend capabilities and joint **v0.1.0** in [the release guide](../../docs/Release.md). All 10 deferred items are retained as future outcomes and gates; they are not added to v0.1.

**Objective**: Let a provisioned Cytokine user sign in, choose an approved model, find saved conversations, and exchange text with reliable progress, stopping, and recovery. Give maintainers repeatable setup, verifiable compatibility, and an evidence-based release process. The existing frontend must work without a replacement product workflow.

**Specification boundary**: This document defines outcomes and acceptance. Implementation constraints and exact browser representations remain in [Architecture](../../Architecture.md), [the frontend agreement](../../docs/API_CONTRACT.md), and [the project constitution](../../.specify/memory/constitution.md). This specification completes no implementation task or release gate.

## Clarifications

### Session 2026-12-06

- Q: For v0.1, should this backend serve one organization or multiple organizations with separate users and data? → A: One organization; each user accesses only their own chats.

## User Scenarios & Testing *(mandatory)*

Priorities establish delivery order. Every story is required for joint v0.1.0. Independent tests can use prepared supporting data or controlled dependencies, with their limitations recorded; they do not replace actual-service release evidence. `USn.m` references below mean acceptance scenario m in story n.

### User Story 1 - Establish a Repeatable Compatible Service (Priority: P1)

As a maintainer, I want a repeatable starting environment and a reviewed set of supported interactions so that the existing frontend can connect and unfinished work cannot be mistaken for a working service.

**Why this priority**: Every capability depends on usable setup, a known agreement, and trustworthy verification.

**Independent Test**: Prepare a clean disposable environment from the documented instructions, verify readiness and missing-configuration behavior, and compare supported interactions against the preserved frontend agreement. This delivers a usable maintenance baseline before user features are complete.

**Acceptance Scenarios**:

1. **Given** documented prerequisites and a clean environment, **When** a maintainer follows setup instructions, **Then** the service starts repeatably with recorded component versions and reports whether required dependencies are ready.
2. **Given** missing or unsafe required real-service settings, **When** startup is attempted, **Then** it fails with safe actionable feedback and does not silently use demonstration responses.
3. **Given** an unfinished or unsupported interaction, **When** it is requested, **Then** the service reports the agreed safe unavailability/error result without claiming successful work or returning an application page as the result.
4. **Given** the preserved agreement and its examples, **When** compatibility checks run, **Then** all supported interactions and progress variants are accounted for, deliberately invalid examples are rejected, and absent tests or required test dependencies cannot produce a pass.
5. **Given** unconfirmed policy, ownership, or actual-service information, **When** review is recorded, **Then** the assumption, responsible role, and release dependency remain visible without a fabricated acknowledgment.

---

### User Story 2 - Sign In and Keep Work Private (Priority: P1)

As a provisioned user within the single organization, I want to sign in with my username and password, remain signed in within the allowed period, and sign out so that only I can access my conversations.

**Why this priority**: Identity and ownership enforcement are prerequisites for private conversations and model use.

**Independent Test**: Provision two throwaway users within the same organization and exercise sign-in, refresh, expiry, rejected requests, and sign-out while confirming that neither can access the other's protected work.

**Acceptance Scenarios**:

1. **Given** an active provisioned account, **When** valid credentials are submitted, **Then** a fresh protected sign-in context replaces the previous one, and refresh restores the session without a browser-readable sign-in secret.
2. **Given** an unknown username or wrong password, **When** sign-in is attempted, **Then** the caller receives indistinguishable generic failure; repeated attempts are limited consistently across service instances with retry guidance.
3. **Given** valid credentials or a valid session, **When** a state-changing action comes from an untrusted origin or lacks current request protection, **Then** it cannot establish a session or modify protected state.
4. **Given** an authenticated session, **When** 30 minutes pass without qualifying activity or eight hours elapse since authentication, **Then** protected access is denied; reads, refresh probes, polling, and observation do not extend either limit.
5. **Given** a valid session, **When** conversation creation, saved-model change, turn submission, or stopping succeeds, **Then** idle lifetime may renew within the original eight-hour absolute boundary.
6. **Given** a signed-in user, **When** sign-out succeeds, **Then** that server session is revoked and its browser context removed; repetition after expiry is safe, and a lost acknowledgment does not undo revocation.
7. **Given** another user's protected resources within the same organization, **When** the user attempts to read, modify, stop, or observe them, **Then** neither content nor resource existence is disclosed.

---

### User Story 3 - Choose an Approved Available Model (Priority: P2)

As a user, I want permitted model choices, explicit availability, and an identifiable model for each answer so that my selection is reliable and understandable.

**Why this priority**: An approved selection is required before chat submission can run.

**Independent Test**: Use prepared permitted, unavailable, and forbidden models to verify catalog/default behavior, saved selection, and answering-model attribution; verify the actual provider separately before promotion.

**Acceptance Scenarios**:

1. **Given** models with different permissions and availability, **When** the catalog is viewed, **Then** only permitted metadata appears, availability is explicit, and private provider settings remain hidden.
2. **Given** a new conversation, **When** a valid available default exists, **Then** it may be selected; otherwise an explicit permitted available selection is required.
3. **Given** a saved model becomes unavailable, **When** the conversation is reopened, **Then** the saved choice remains identifiable and replacement requires the user's explicit choice.
4. **Given** a selected model, **When** a turn is accepted, **Then** that exact permitted model remains attached to the answer even when subsequent turns use another model.
5. **Given** a failed provider, invalid model, or malformed provider output, **When** generation is attempted, **Then** the result is truthful and safe without hidden substitution or demonstration fallback.

---

### User Story 4 - Find and Reopen Owned Conversations (Priority: P2)

As a user, I want saved conversations ordered by recent activity, searchable by title, and restorable with their model and messages so that I can return to earlier work.

**Why this priority**: Persistent navigation provides continuity and the history needed for later turns.

**Independent Test**: Prepare more than 30 conversations and more than 50 messages in one conversation; search, page, change a saved model, restart the service, and reopen saved work under both accounts.

**Acceptance Scenarios**:

1. **Given** a blank new-conversation view, **When** no message has been submitted, **Then** no saved conversation is required; first submission creates one saved conversation whose first accepted user message supplies a deterministic title.
2. **Given** more conversations than fit on a page, including tied activity times, **When** history is searched or continued, **Then** only owned title matches appear in deterministic order and continuation cannot escape the current user's search.
3. **Given** a saved conversation, **When** reopened or refreshed after restart, **Then** its selected model, ordered messages, partial/final answer states, and active generation identity are restored.
4. **Given** no active generation and the current conversation revision, **When** a permitted replacement model is selected, **Then** later turns use it while older answers retain their original model attribution.
5. **Given** stale conversation details or active generation, **When** a model change is attempted, **Then** it cannot overwrite newer state or change the active answer's model.
6. **Given** accepted creation with a lost acknowledgment, **When** the unchanged action is retried with its original retry identity, **Then** the same conversation and original acknowledgment return without another saved conversation.

---

### User Story 5 - Submit One Durable Turn and Stop It Honestly (Priority: P2)

As a user, I want one durable turn per accepted message and a truthful completion, failure, or cancellation outcome even if the connection or processing service fails.

**Why this priority**: An accepted message is a commitment; duplicate work, lost turns, and false completion invalidate that commitment.

**Independent Test**: Exercise controlled success, delay, failure, duplicate delivery, restart, and cancellation. Verify one accepted user/assistant pair and one authoritative terminal result per accepted turn.

**Acceptance Scenarios**:

1. **Given** valid content, current conversation details, and a permitted saved model, **When** a turn is accepted, **Then** its user message, pending answer, generation identity, original acknowledgment, and responsibility to perform work are saved together before acknowledgment.
2. **Given** blank/oversized input, exceeded context allowance, forbidden model, or stale selection, **When** submitted, **Then** no partial turn is accepted and neither accepted text nor prior history is silently changed to make it fit.
3. **Given** two different submissions competing for one conversation, **When** received concurrently, **Then** at most one nonterminal turn is accepted and the other conflicts; another owned conversation may proceed within configured capacity.
4. **Given** a lost acknowledgment or an already finished original generation, **When** the same submission is retried unchanged, **Then** its original acceptance result returns before newer-state conflicts can reject replay; changed content under that identity conflicts.
5. **Given** duplicate or delayed processing of accepted work, **When** competing processors attempt changes, **Then** only one answer is committed and obsolete processing cannot overwrite an authoritative or terminal result.
6. **Given** accepted work and a service interruption, **When** processing recovers, **Then** unstarted work is recoverable but interrupted running work fails durably with saved partial output, without automatic regeneration.
7. **Given** active generation, **When** Stop is requested, **Then** stopping stays pending until an authoritative terminal result; repeated Stop is safe and concurrent completion may win only as the single final result.
8. **Given** queue or provider delay, **When** 120 seconds from acceptance elapse, **Then** the work is no longer eligible to continue and resolves to timeout with partial output preserved; queue wait grants no additional allowance.

---

### User Story 6 - Recover Output Without Repeating Work (Priority: P2)

As a user, I want incremental answers and recovery after navigation, refresh, or interruption so that I see the same committed answer without missing or duplicated text.

**Why this priority**: Reliable observation makes durable generation usable across ordinary browser and network interruptions.

**Independent Test**: Interrupt observation of one accepted turn at several positions, reopen from saved state, and compare recovered content/status with the authoritative answer. Repeat with cancellation, partial failure, expired recovery history, and session revocation.

**Acceptance Scenarios**:

1. **Given** accepted generation, **When** output becomes visible, **Then** all progress reflects saved content/status with a consistent order and no advertised uncommitted text.
2. **Given** a user changes conversations or closes the observer, **When** generation continues, **Then** detaching observation does not cancel it and returning observes the same generation.
3. **Given** saved partial content and its matching recovery position, **When** observation resumes, **Then** already saved text is not appended twice and later committed output is not skipped.
4. **Given** output is committed while recovering past progress and joining live observation, **When** the observer catches up, **Then** the transition introduces no missing committed output.
5. **Given** expired progress history, **When** recovery is requested, **Then** expiry is explicit and saved answer/generation state remains available for recovery without starting another generation.
6. **Given** closure without an observed terminal outcome, **When** the user returns, **Then** authoritative saved state determines active/completed/failed/cancelled status; closure alone never means success.
7. **Given** session expiry or revocation during observation, **When** access is revalidated within 15 seconds, **Then** private observation ends without cancelling work or extending session lifetime.
8. **Given** slow/multiple readers, fragmented text, or an invalid recovery position, **When** observed, **Then** a reader cannot block generation or other users, complete text is preserved, and invalid positions produce a safe explicit error.

---

### User Story 7 - Release with Verifiable Readiness (Priority: P3)

As a release owner, I want a candidate proven with the real frontend and inference path, known operational limits, and a rehearsed recovery procedure so that live release claims are accurate and reviewable.

**Why this priority**: Release preparation follows the working capabilities and is mandatory before promotion to users.

**Independent Test**: Evaluate one immutable candidate in authorized staging, execute the five journeys and security/restart cases, inspect evidence and compatibility identities, and rehearse upgrade, backup recovery, and return to a supported prior version.

**Acceptance Scenarios**:

1. **Given** the existing frontend at its intended secure application entry point, **When** a user opens saved work directly, signs in, selects a model, sends, observes, stops, refreshes, and signs out, **Then** the journey works without errors becoming application pages or all output being withheld until completion.
2. **Given** two provisioned throwaway users and an actual permitted model, **When** live checks exercise foreign access, lost acknowledgments, interruption, Stop, timeout, and restart, **Then** actual outcomes satisfy the same requirements and remain distinguishable from simulated evidence.
3. **Given** operational measurements, **When** readiness is reviewed, **Then** queue wait, time to first output, stopping behavior, supported capacity, retention/recovery, and remaining limits are recorded without unmeasured performance claims.
4. **Given** a candidate and supported prior version, **When** upgrade, rollback, and backup restoration are rehearsed, **Then** required user data and accepted-work semantics survive without a destructive restoration step solely to enable rollback, and actual results are recorded.
5. **Given** unresolved ownership, actual dependencies, critical defects, or deployment authorization, **When** readiness is recorded, **Then** applicable gates remain open and no issued v0.1.0 release is claimed.

### Edge Cases

- Username variants collide after normalization, an account is inactive, or meaningful password whitespace must be preserved.
- Old sign-in contexts are reused after rotation; sign-out acknowledgments are lost; a session expires mid-observation.
- Several service instances receive login attempts, or untrusted forwarding information attempts to bypass origin/throttling policy.
- Catalog/default data is empty, invalid, unavailable, forbidden, or changes between viewing and submission.
- A second tab changes the saved model/revision while a draft or active answer exists.
- Title search includes literal wildcard-like characters; timestamps tie; continuation belongs to another query/user.
- Older-message pages are empty or split an active answer; a separately read generation state is newer than a saved message.
- Identical retries race, arrive after terminal completion, cross users/resources, or approach minimum retention expiry.
- The same client message identity is reused with another retry identity; the recorded collision policy must prevent unintended duplicates.
- Failure occurs between acceptance steps, before processing, after authority is acquired, during partial output, or after final save before observation.
- Two processors receive the same work, an obsolete processor returns late, or a progress wake-up notification is lost.
- Stop, completion, timeout, and recovery compete; the active-conversation capacity must be released once.
- Queue wait exhausts the deadline or an outage spans it; restarting cannot grant a fresh generation allowance.
- Provider output is malformed, oversized, unexpectedly closed, unavailable, or cannot halt underlying computation immediately.
- Progress recovery positions are negative, malformed, conflicting, future, expired, or overlap already recovered text.
- Slow observers disconnect mid-character; terminal output exists but its final progress signal was not observed.
- Cleanup runs near replay/retry expiry while accepted work is active or the saved answer must remain available.
- Production starts with local-only session settings, missing dependencies, unsafe diagnostics, or demonstration fallback.
- Upgrade/rollback versions disagree, a recovery rehearsal fails, or a required owner/review acknowledgment is absent.

## Requirements *(mandatory)*

The following `FR-001` onward IDs are backend feature requirements. The frontend's five capabilities retain distinct `FR-01` through `FR-05` identifiers.

### Functional Requirements

#### Baseline and compatibility

- **FR-001**: The service MUST support the existing frontend's agreed sign-in, model selection, saved conversation, durable turn, and recovery behaviors without a replacement workflow; every agreed interaction/progress variant MUST be accounted for in verification.
- **FR-002**: Maintainers MUST be able to recreate the documented local environment with recorded compatible versions, verify service/dependency readiness, and perform controlled forward upgrades against a disposable environment.
- **FR-003**: Missing required configuration, unsafe production settings, missing dependencies, and unfinished interactions MUST fail explicitly with safe actionable feedback, without silently substituting demonstrations or acknowledging unperformed work.
- **FR-004**: Checks MUST distinguish valid/invalid examples, unobserved scenarios, and observed service behavior; missing required coverage, absent tests, or unavailable required test dependencies MUST NOT pass silently.
- **FR-005**: Decisions MUST record unresolved policies, actual review acknowledgments, responsible roles, and environment dependencies. Provisional agreement or passing checks MUST NOT become fabricated joint approval.

#### Identity and privacy

- **FR-006**: Authorized operators MUST provision active username/password accounts outside the user interface using agreed normalization/uniqueness; no public registration or default demonstration account is enabled.
- **FR-007**: Sign-in MUST establish a server-controlled session, replace prior sign-in/request-protection context, preserve password content during verification, protect stored credentials, and keep sign-in secrets inaccessible to browser scripts.
- **FR-008**: Unknown-user/wrong-password failures MUST be indistinguishable; repeated attempts MUST be limited consistently across service instances with retry guidance under a recorded bounded-attempt policy.
- **FR-009**: Every state-changing action MUST validate trusted application origin. Sign-in and mutations with a valid context, including sign-out, MUST also validate current session-bound request protection; missing, forged, or stale protection MUST NOT authorize them. Only the absent/expired-context sign-out exception in FR-011 is permitted.
- **FR-010**: Sessions MUST enforce 30-minute idle and eight-hour absolute limits. Only successful authenticated conversation creation, model change, turn submission, and Stop may renew idle time; reads/probes/polling/observation never renew it.
- **FR-011**: Sign-out MUST revoke the session and remove its browser context. Repetition with absent/expired context MUST remain safe after origin validation; a valid context still requires request protection.
- **FR-012**: v0.1 MUST serve one organization with private per-user conversations. All conversation/message/generation/Stop/output access MUST enforce current server-derived ownership; membership in the same organization MUST NOT grant access to another user's work. Missing/foreign resources MUST be indistinguishable and supplied identity/tenant claims MUST NOT grant access. Multi-organization access and organization-management workflows are outside v0.1.
- **FR-013**: Private responses MUST prevent unintended cache reuse. Errors/logs/analytics/diagnostics/evidence MUST exclude passwords, session/request-protection secrets, provider keys, prompts, and transcripts except content intentionally returned in the authorized interaction.

#### Models and inference

- **FR-014**: Users MUST see only permitted model metadata, explicit availability/text capabilities, and a permitted available default when supplied; provider settings remain private.
- **FR-015**: New conversations MUST require a valid available model or valid default. Unavailable saved choices MUST require explicit user replacement rather than automatic substitution.
- **FR-016**: Accepted turns/answers MUST retain exact model identity. Saved-model changes affect only later turns and MUST be rejected during active work or for stale conversation revision.
- **FR-017**: Actual model identities, input/output allowances, incremental behavior, failures, and cancellation limits MUST be verified before live promotion; unknown values cannot be described as measured facts.
- **FR-018**: Inference MUST use approved server-controlled destinations with bounded waits/output. Malformed/unavailable provider behavior becomes safe explicit failure; user inputs cannot replace trusted history, identity, provider destination, or system policy.

#### Saved conversations and retry safety

- **FR-019**: A blank conversation remains unsaved until first submission. Saved creation requires a valid model/stable identity, and the first accepted user message supplies a deterministic title capped at 80 characters.
- **FR-020**: Owned history MUST use deterministic recent-activity ordering and title-only substring search, with default 30/max 100 items, trimmed search capped at 100 characters, and literal search characters that do not unexpectedly broaden matching.
- **FR-021**: History continuation MUST be owner/query-bound; malformed or mismatched continuation MUST fail safely without exposing foreign records.
- **FR-022**: Saved conversation reads MUST restore metadata/model/active generation and ordered messages. Latest-message pages default to 50/max 100, ascending within a page, with immediately older continuation.
- **FR-023**: Conversation revisions MUST advance on accepted user/model changes and terminal updates, not every text fragment. Stale changes cannot overwrite newer state; identity/history fields cannot become writable through model changes.
- **FR-024**: Creation/turn retry records MUST remain owner/action/resource-scoped for at least 24 hours; unchanged retries return original acknowledgments/identities despite later state changes, while changed content under the same identity conflicts.
- **FR-025**: Concurrent identical retries MUST cause one accepted effect; retries cannot cross owners/resources, and unchanged accepted replay is resolved before current revision/active-turn conflicts reject it.
- **FR-026**: Saved messages, ordering, models, partial/terminal output, and required retry results MUST survive restart. Failed acceptance MUST leave no partially accepted turn.

#### Durable turns and stopping

- **FR-027**: Text MUST contain non-whitespace content and at most 32,000 characters; separate context/output allowances MUST be enforced without silently truncating accepted text/history or partially accepting rejection.
- **FR-028**: Acceptance MUST save user message, pending answer, selected model, generation identity, conversation update, original acknowledgment, and work responsibility together before reporting success.
- **FR-029**: Each conversation MUST have at most one nonterminal generation; competing different submissions conflict without another accepted pair. Separate conversations may proceed within recorded user/service capacities.
- **FR-030**: Duplicate delivery, competing processing, and obsolete processing MUST NOT create duplicate committed turns or overwrite authoritative/terminal output; processing that loses authority cannot make conflicting changes.
- **FR-031**: Unstarted accepted work MUST remain recoverable. Interrupted running work MUST fail durably with saved partial output and no automatic regeneration; the user can intentionally submit a new action afterward.
- **FR-032**: The generation deadline MUST be 120 seconds from acceptance including queue wait. Work cannot continue beyond it or restart with a new allowance; recovery resolves overdue work to timeout when reconciliation is available.
- **FR-033**: Stop MUST record cancellation intent and remain pending until terminal result; repetition returns current state, including an already terminal result. Navigation/observer disconnection MUST NOT cancel work.
- **FR-034**: Completion/cancellation/timeout/failure MUST choose one authoritative terminal result with matching saved answer status/content, released active-conversation capacity, and updated conversation revision.
- **FR-035**: Completed answers MUST preserve full authoritative content; failed/cancelled answers retain committed partial text with accurate labels. Connection/provider closure alone cannot create false completion.

#### Output and recovery

- **FR-036**: Visible progress MUST describe committed content/status in one gap-free order per generation; each saved answer state MUST carry its matching recovery position, including non-text progress.
- **FR-037**: Recovery of past output and observation of new output MUST join without gaps. Authoritative full content replaces accumulated partial text where needed; exactly one terminal progress result exists.
- **FR-038**: Hydration MUST pair saved content/status with that answer's recovery position rather than a newer separately read generation position. Reconnect/refresh/navigation/polling never start a new generation.
- **FR-039**: Progress remains recoverable throughout active life and at least 24 hours after termination. Expired history MUST produce explicit saved-state recovery guidance; authoritative saved answers remain independently available under approved retention policy.
- **FR-040**: Invalid/negative/future/conflicting positions MUST fail safely before observation starts. Terminal progress drains before closure, and closure alone never means completion.
- **FR-041**: Connected observers MUST receive liveness indication and session/revocation/ownership revalidation at least every 15 seconds while service is available; unauthorized observation ends without cancelling work or renewing idle lifetime.
- **FR-042**: Multiple/slow/interrupted/fragmented readers MUST NOT block generation or leak content across users/conversations; bounded resources and recovery preserve text, including split multi-byte characters.

#### Live integration and release evidence

- **FR-043**: Existing frontend journeys MUST work through the actual secure entry point: direct saved navigation, session restoration, models/history, incremental output, Stop, recovery, and sign-out. Application fallback cannot conceal service errors or withhold all progress until completion.
- **FR-044**: Authorized live acceptance MUST use two provisioned throwaway users and actual permitted inference, covering foreign access, uncertain retries, Stop/terminal races, timeouts, expired recovery, and restart as well as happy paths.
- **FR-045**: Operational evidence MUST distinguish queue wait, time to first output, stopping/provider duration, recovery, capacity, and failures without content/secrets. Numeric production targets, bounded throttling, and concurrency policies MUST be recorded from measured conditions before release.
- **FR-046**: Cleanup MUST preserve active work and required retry/recovery windows plus authoritative answers under approved retention. Backup/restore, dependency risks, health, shutdown, and capacity readiness require reviewed evidence before promotion.
- **FR-047**: Controlled upgrades/compatible rollbacks MUST preserve required data and accepted-work semantics without automatic destructive restoration to enable rollback. Supported prior version, compatibility conditions, procedures, and rehearsals MUST be recorded.
- **FR-048**: Completion claims MUST identify actual checks/environment/revision or artifact/task mapping/limits/prerequisites. Simulated, local, actual-inference, and staging evidence stay distinct; missing/failed required checks remain visible.
- **FR-049**: Candidates MUST identify immutable service/frontend, agreement, runtime/dependency, saved-state revision, model, and hosting identities plus actual owners. Critical access/lost-work/duplicate-turn/false-completion/recovery defects block promotion.
- **FR-050**: Issued v0.1.0 requires the reviewed candidate, all five live capabilities, required acknowledgments, authorized rollout, and post-rollout success. Specifications/demonstrations/check configuration cannot approve releases or modify owner-controlled acceptance markers.

### Key Entities *(include if feature involves data)*

- **User account**: Provisioned identity within the single organization, normalized unique username, display name, active status, protected credential, and privately owned conversations; organization membership does not grant access to other users' work.
- **Session context**: Anonymous preparation or authenticated identity with request protection, idle/absolute expiry, and revocation.
- **Permitted model**: Exact identity, display metadata, availability, text capabilities, known limits, and optional valid default.
- **Conversation**: Owned discussion, title, selected model, revision/activity times, messages, and optional active generation.
- **Message**: Ordered user/assistant content with status, user reconciliation identity where applicable, answering model/generation, and saved recovery position.
- **Generation**: One accepted turn's identity/model/lifecycle/deadline, linked answer, and safe failure where applicable.
- **Accepted work responsibility**: Durable responsibility to process an accepted turn, with unstarted/current-authority/resolved state supporting recovery without another turn.
- **Retry record**: Owner/action/resource-scoped original action identity, original content identity/acknowledgment, and retention boundary.
- **Progress record**: Ordered committed output/state and terminal outcome used for recovery and live observation.
- **Decision and evidence record**: Actual decision/responsible role/source task/environment/revision/observed result/limits/promotion status.
- **Release candidate**: Immutable compatible delivery identities, required evidence, upgrade/rollback relationships, owner, and authorized rollout outcome.

### Task-to-Requirement Traceability

Every checkbox task in the roadmap has exactly one primary row below. Cross-story dependencies are intentional. The roadmap remains the implementation work list; this specification creates no duplicate completion ledger.

| Source task | Required outcome / acceptance focus | Feature requirements | Acceptance story |
| --- | --- | --- | --- |
| B00.1 | Agreement/policy/retry review, real owners and pending decisions | FR-001, FR-005, FR-024–FR-025, FR-050 | US1.4–US1.5 |
| B00.2 | Repeatable safe environment, readiness, honest errors | FR-002–FR-003, FR-013 | US1.1–US1.3 |
| B00.3 | Valid/invalid compatibility checks, upgrade and absent-check safeguards | FR-002, FR-004, FR-048 | US1.4 |
| B01.1 | Unique provisioned users and protected persistent identity/session state | FR-006–FR-007, FR-012–FR-013 | US2.1, US2.7 |
| B01.2 | Sign-in replacement/restoration, generic failure, safe sign-out | FR-007–FR-008, FR-011 | US2.1–US2.2, US2.6 |
| B01.3 | Origin/request protection and exact idle/absolute lifecycle | FR-009–FR-010 | US2.3–US2.5 |
| B01.4 | Shared bounded sign-in throttling and safe diagnostics | FR-008, FR-013, FR-045 | US2.2 |
| B01.5 | Two-user auth lifecycle and frontend connection evidence | FR-007–FR-013, FR-048 | US2.1–US2.7 |
| B02.1 | Permitted catalog, availability, default | FR-014–FR-015 | US3.1–US3.3 |
| B02.2 | Approved provider, bounded failure/cleanup, no fallback | FR-018, FR-033, FR-035 | US3.5, US5.7 |
| B02.3 | Actual model/limit/output/Stop evidence | FR-017–FR-018, FR-045, FR-048 | US3.4–US3.5, US7.2–US7.3 |
| B03.1 | Durable owned conversation/message/retry state | FR-012, FR-019, FR-022–FR-026 | US4.1, US4.3, US4.6 |
| B03.2 | Owned title search/paging and retry-safe creation | FR-019–FR-021, FR-024 | US4.1–US4.2, US4.6 |
| B03.3 | Saved-model/revision checks and ordered message pages | FR-016, FR-022–FR-023 | US4.3–US4.5 |
| B03.4 | Original scoped acknowledgment and concurrent retry safety | FR-024–FR-025, FR-046 | US4.6, US5.4 |
| B03.5 | Restart/order/title/history correctness, all-or-nothing acceptance | FR-019, FR-022, FR-026–FR-028 | US4.1, US4.3, US5.1–US5.2 |
| B04.1 | Single active turn and authoritative terminal decision | FR-029–FR-030, FR-034 | US5.3, US5.5, US5.7 |
| B04.2 | Validated durable acceptance and unchanged original retry | FR-024–FR-025, FR-027–FR-029 | US5.1–US5.4 |
| B04.3 | Durable processing, duplicate/obsolete processor protection | FR-028–FR-031, FR-036 | US5.1, US5.5–US5.6 |
| B04.4 | Owned status/Stop, pending stopping, truthful final state | FR-012, FR-033–FR-035 | US5.7 |
| B04.5 | Restart/orphan/deadline recovery without regeneration | FR-026, FR-030–FR-032, FR-034 | US5.5–US5.8 |
| B04.6 | Actual-process failure/race/output evidence | FR-030–FR-035, FR-045, FR-048 | US5.1–US5.8 |
| B05.1 | Committed output/state/recovery-position consistency | FR-034–FR-037 | US6.1, US6.3–US6.4 |
| B05.2 | Gap-free bounded observation and liveness/terminal closure | FR-036–FR-037, FR-040–FR-042 | US6.1, US6.4, US6.8 |
| B05.3 | Recovery-position checks, retention, saved-state fallback | FR-038–FR-040, FR-046 | US6.3–US6.6 |
| B05.4 | Current session/revocation/ownership checks while observing | FR-010, FR-012, FR-041 | US6.7 |
| B05.5 | Frontend interruption/refresh/restart recovery evidence | FR-035, FR-038–FR-044, FR-048 | US6.1–US6.8 |
| I01 | Actual secure entry point, private sessions, direct navigation/live output | FR-007, FR-013, FR-041, FR-043 | US7.1 |
| I02 | Five journeys and missing two-user/restart/race live checks | FR-001, FR-044, FR-048 | US7.1–US7.2 |
| I03 | Measured limits, safe operation, backup/upgrade/rollback evidence | FR-045–FR-049 | US7.3–US7.4 |
| I04 | Immutable reviewed candidate, known limits, authorized release | FR-048–FR-050 | US7.4–US7.5 |

### Frontend and Release Alignment

| Existing frontend scope | Backend source work | Stories | Joint release condition |
| --- | --- | --- | --- |
| FR-01 / T01 integration; T00/B00 prerequisites | B00.1–B00.3, I01 | US1, US7 | Repeatable setup and actual application entry point |
| FR-02 / T02 sign-in; T036–T045 | B01.1–B01.5 | US2 | Real private session lifecycle |
| FR-05 / T05 model choice; T056–T064 | B02.1–B02.3, B03.3 | US3, US4 | Actual permitted identities and saved choices |
| FR-03 / T03 saved list; T046–T055 | B03.1–B03.5 | US4 | Owned searchable/paged persistent history |
| FR-04 / T04 conversation; T065–T083 | B03–B05 | US5, US6 | One durable turn and exact recovery |
| T06/T07 verification/release; T089/T090/T093 | I01–I04 and all B00–B05 | US7 | Actual-service evidence and owner-controlled acceptance |

The existing M0–M6 backend milestones remain incremental labels under joint v0.1.0. This specification changes neither those labels nor frontend task/release markers.

### Deferred Outcomes and Entry Gates

Every deferred source item is covered below. These are candidate outcomes, not active functional requirements or v0.1 acceptance promises. Future implementation requires separately agreed scope and specification; this invocation creates only the current feature.

| Source item | Future outcome | Future acceptance outline / entry gate |
| --- | --- | --- |
| F01 | Manage titles, archive state, and conversation deletion | Verify ownership, allowed lifecycle changes, and cleanup after retention/deletion policy is agreed |
| F02 | Inspect agent activity and run details | Verify ordered understandable activity/private-data boundaries after runtime and public activity vocabulary are agreed |
| F03 | Approve/reject a specific pending action | Verify exact-version binding, expiry, and single resume after durable approval semantics are specified |
| F04 | Use selected account settings or expanded sign-in methods | Verify selected journeys against confirmed directory/product/security requirements; no new identity mechanism is assumed |
| F05 | Use prioritized branching/sharing/folders/model comparison | Specify selected capabilities separately and verify access/ordering/concurrency; the entire bundle is not implicitly selected |
| R01 | Establish an authorized evidence corpus and evaluation basis | Agree corpus/access/deletion, document handling, evidence selection, and measurable evaluation criteria before ingestion |
| R02 | Upload authorized documents with truthful version/processing state | Verify immutable versions, permissions, failures, replacement, limits, and cleanup after storage/document policy decisions |
| R03 | Receive answers grounded in permitted evidence | Verify permission filtering before use, context allowance, and provenance after R01/R02 and an evaluation baseline |
| R04 | Select knowledge and inspect valid source citations | Verify references resolve to authorized exact document versions and forged/revoked sources cannot appear valid; coordinate the future frontend agreement |
| R05 | Evaluate retrieval/citation quality and prevent foreign disclosures | Run a labeled evaluation with agreed thresholds, unauthorized-source denials, and valid evidence references before retrieval promotion |

F01–F05 remain v0.2 candidates. The RAG increment has no committed release number. No deferred item enables uploads, tools, approvals, public sharing, or automatic conversation indexing in v0.1.

### Constitution Compliance Review

Reviewed against constitution **1.0.0** at requirements level only. Application conformance and release approval remain pending.

| Principle / constraint | Coverage | Review |
| --- | --- | --- |
| I. Frontend compatibility | FR-001, FR-004–FR-005, FR-014–FR-018, FR-023–FR-025, FR-036–FR-040; exact representations remain in the preserved agreement | Aligned; agreement acknowledgment/runtime evidence pending |
| II. Identity/private data | FR-006–FR-013, FR-018, FR-041, FR-044–FR-046 | Aligned; implementation/security evidence pending |
| III. Durable accepted work | FR-024–FR-035 | Aligned; atomicity/authority/restart/race evidence pending |
| IV. Committed recoverable observation | FR-035–FR-042 | Aligned; ordered output/recovery evidence pending |
| V. Evidence before completion | FR-004–FR-005, FR-044–FR-050 | Aligned; no implementation task completed by this specification |
| Scope/architecture/environment/release governance | Traceability, deferred scope, FR-002–FR-003, FR-017–FR-018, FR-043–FR-050, assumptions | No requested deviation; implementation constraints remain mandatory planning inputs |

## Success Criteria *(mandatory)*

### Measurable Outcomes

These are planned acceptance targets, not measured results. They describe user/maintainer outcomes independent of implementation choices.

- **SC-001**: All five frontend capabilities pass required actual-service journeys against one reviewed candidate; every one of the 31 implementation tasks has linked acceptance evidence before promotion.
- **SC-002**: Two provisioned test users within the same organization complete their own journeys with zero successful access to one another's conversation/message/generation/Stop/output and zero leaked foreign content/metadata in the required negative suite.
- **SC-003**: At least 20 sequential and 10 simultaneous unchanged retries per creation/submission action produce exactly one conversation or accepted turn and the same original acknowledgment/identities. Changed-content retries produce no second effect.
- **SC-004**: With more than 30 conversations and more than 50 messages in prepared owned history, users can search, page, refresh, restart, and reopen with zero unauthorized or incorrectly ordered results and the saved model restored.
- **SC-005**: Tests at five fault positions—after acceptance before processing, after processing authority is acquired, during saved partial output, during a terminal race, and after terminal save before observation—show zero lost accepted message pairs, duplicate committed turns, silent regenerations, or falsely completed partial answers.
- **SC-006**: All required navigation/refresh/disconnect/late-observation/past-live-overlap/expired-history journeys recover text equal to the authoritative answer, with zero missing/duplicated committed fragments and no additional accepted generation.
- **SC-007**: Controlled-time checks deny protected access after 30 idle minutes or eight absolute hours; background-only activity never extends them, and active revoked/expired observers lose access within 15 seconds while service is available.
- **SC-008**: Every deadline case includes queue wait within the 120-second allowance; work cannot continue/restart with a fresh allowance afterward and resolves to a saved timeout when reconciliation is available, preserving committed partial text.
- **SC-009**: Every Stop/completion/timeout race yields one authoritative final result, releases the conversation for later valid work, and preserves matching full/partial content; detaching an observer alone cancels zero accepted turns.
- **SC-010**: One clean setup, one supported upgrade, one compatible rollback, and one backup/restore rehearsal each have reproducible instructions, recorded results, and verified data-integrity criteria. Rollback requires no destructive restoration; backup recovery meets its recorded recovery-point and recovery-time objectives.
- **SC-011**: The release record contains all required immutable identities, actual owners, actual-service results, known limits, and promotion conditions, with zero unresolved critical access/data-loss/duplicate-turn/false-completion/recovery defects accepted as live readiness.

## Assumptions

1. **Full roadmap, one feature**: "Specify all the tasks" means all 31 active tasks plus explicit treatment of every deferred item in one feature. It requests no runtime implementation, additional execution checklist, branch, or release.
2. **Product boundary**: v0.1 serves one organization and covers the five existing capabilities for provisioned users whose conversations are private to their owner. Multiple organizations, organization administration, and tenant selection are outside this release; no clinical workflow or specialized compliance regime is inferred.
3. **Agreement**: `0.1.0-provisional.1` remains the compatibility baseline. This specification introduces no replacement browser representations or joint acknowledgment; differences require coordinated review.
4. **Accounts**: Username normalization must match the confirmed directory before provisioning. The recorded trim/normalization proposal is provisional, passwords remain exact, and account recovery/public registration remain deferred.
5. **Message-identity collisions**: Reusing a user-message identity with another retry identity must not create an unintended duplicate. B00.1 must settle the exact agreed response before affected implementation; this specification invents no new public error.
6. **Interrupted work**: Unstarted work can recover; interrupted running work fails durably with committed partial output. No automatic regeneration or exactly-once external computation is promised.
7. **Time and outages**: The acceptance deadline runs through interruption. Complete outage prevents delivering a result; recovery reconciles overdue work without granting more generation time. Fifteen-second observer checks assume service availability.
8. **Retention**: Retry results persist at least 24 hours; progress persists throughout active life and at least 24 hours after termination. Conversation/backup/deletion policies must be agreed before release; no transcript lifetime is invented.
9. **External dependencies**: Real users, account identity source, actual model identities/limits, permitted inference access, secure hosting, backup service, capacities, and named owners remain the pending items in [integration decisions](../../docs/INTEGRATION_DECISIONS.md). Single-organization scope is confirmed in this session; local planning can proceed, while live promotion depends on the remaining decisions and evidence.
10. **Limits**: Existing content/page/session/deadline/recovery limits remain unchanged. SC-003 retry counts are proposed acceptance workloads, not a production capacity promise; production throughput/latency targets require actual measurement.
11. **Planning and evidence**: Architecture/constitution govern implementation choices. The plan must honor them and check compliance. Fixtures and simulated frontend success cannot prove backend behavior; live writes require authorized disposable environments/throwaway accounts.
12. **Project boundary**: Sibling projects stay read-only; actual frontend/release acceptance markers stay in their owning workflow. No commit, runtime, deployment, or approval is implied by this specification.
