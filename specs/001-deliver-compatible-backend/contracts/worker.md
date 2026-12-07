# Internal Durable Worker Contract

This is an internal process/service boundary, not another browser API. The initial transport is PostgreSQL job rows. A future managed transport may carry only versioned stable run identity and correlation metadata; it must still use the same DB authority checks. No executable browser callback endpoint is added.

## Accepted job identity

- `run_id`: trusted database run identity.
- Internal envelope version: 1 for a future transport adapter.
- Optional delivery/request correlation ID: diagnostic only, never an authorization substitute.
- No caller-supplied owner, prompt, conversation history, provider URL, model override, lease epoch, or approval.

The authoritative owner/model/history/deadline and current state come from persisted accepted state. A delivery acknowledgment means only that the transport was handled; it does not claim a completed assistant answer.

## Claim/start/renew/finalize

1. Read a bounded ordered set of available job candidates without taking a job lock that will later invert chat/run locking.
2. In a short transaction lock chat → run → job, recheck live state/deadline/availability, and claim only eligible work. A queued Stop intent takes cancellation-only cleanup.
3. Commit running status, execution-start time, canonical lease owner/new epoch, run.started, and matching assistant watermark **before** calling the provider. At this point recovery treats work as started, even if a crash prevented the external request.
4. Use one bounded async provider client per process. Execution/lease/cancellation watchdogs own separate short DB sessions. Do not hold a transaction across provider I/O.
5. Every renewal/event/result verifies current epoch/owner/live lease/deadline after relevant locks. Reject obsolete authority, terminal work, and late output. Renewal cannot extend the acceptance deadline.
6. Common terminal arbitration persists run/message/chat/job changes and the terminal event together. Completion writes full content and its ordered two-event ending. Failure/cancel retains committed partial text.
7. Reconciliation leaves eligible unstarted work claimable, invalidates expired authority, fails interrupted started work safely, resolves queued cancellation, and applies the fixed deadline. It never generates a replacement answer automatically.

Development lease is 30 seconds with five-second renewal; poll/reconciliation interval one second. These are configurable design defaults requiring process-fault tests and tuning. Queue wait is included in 120 seconds from acceptance. Closing a provider socket attempts upstream cancellation but does not prove underlying compute stopped; late output cannot commit regardless.

## Provider adapter interface

The internal adapter resolves configured approved catalog/served IDs, checks verified context/output budgets, constructs system/authorized stored history, and yields normalized text/completion/failure signals. It supports explicit cleanup and reports known cancellation limitations. The executor, not the adapter, owns transactions and public event numbering.

Provider discovery cannot grant access; user grants/catalog policy remain separate. A model without verified counting/tokenizer/limit configuration cannot accept generation simply because the provider returned its name. Actual discovery/counting/stream/Stop behavior is verified by B02.3 before promotion. Test providers are injected only in test wiring; real mode has no fallback.

No transport retry may repeat a started provider generation. Retries of safe catalog/discovery reads may be bounded separately. Acknowledged DB acceptance, duplicate transport delivery, exactly-once committed result, and exactly-once external computation are distinct; only the first three are addressed by the chosen design, with duplicate deliveries safely handled.

## Operator and failure evidence

Verify at least two independent processing roles against one disposable PostgreSQL instance. Kill after acceptance, after start-marker commit but before send, during output, and after terminal commit. Pause an old worker past lease expiry, deliver its job twice, lose notifications, and race Stop/timeout/completion. Assert no stale commit, duplicate accepted pair, event gap, or false completion. Preserve redacted exact outcomes rather than assuming a graceful shutdown proves crash recovery.
