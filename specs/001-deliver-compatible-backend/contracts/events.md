# Committed Progress and SSE Contract

Source: [event schemas](../../../contracts/frontend/schemas/events.schema.json) and [browser agreement](../../../docs/API_CONTRACT.md). These are the six existing event types; no new public variant is defined.

| Event type | Additional fields beyond run_id/seq/type | Committed effect |
| --- | --- | --- |
| `run.started` | None | Running/start marker; advance assistant watermark |
| `message.delta` | message_id, delta | Append text exactly once to stored assistant state |
| `message.completed` | message_id, content | Replace with authoritative full completed text |
| `run.completed` | message_id, chat_version | Terminal completion and chat active-slot release |
| `run.failed` | message_id, error `{code,message}` | Preserve partial output and terminal failed state |
| `run.cancelled` | message_id, chat_version | Preserve partial output and terminal cancelled state |

## Persistence and framing

Sequences are positive, contiguous within one run, allocated with a row-locked transactional counter. Assistant placeholder watermark is zero. Every event, including started/non-text/terminal events, commits with run sequence and materialized message content/status/watermark before publication. Terminal arbitration produces exactly one terminal run event; completion's message event precedes its run event.

UTF-8 frames have `id: <seq>`, `event: <type>`, JSON `data: ...`, and a blank-line terminator. Newlines/control characters in payload text are JSON-escaped. SSE ID/envelope seq and event/type must agree. Heartbeat comments such as `: heartbeat` are not persisted generation events and do not advance sequence or renew idle expiry.

Response is `text/event-stream` with no-store and buffering disabled at the edge. Do not compress/buffer a whole response. The existing frontend rejects a frame over 1 MiB; measure the fully encoded frame, including JSON escaping/headers. Delta frames target at most 64 KiB; split text before event-number allocation. Full-content completion cannot be split into multiple message.completed fragments; the proposed 128 KiB raw UTF-8 assistant cap plus final encoded-frame guard keeps completion compatible. Guard exhaustion records failure, not truncated completion.

## Preflight and replay

1. Authorize current identity/session and resource owner before exposing cursor/state details.
2. Resolve nonnegative after or Last-Event-ID; if both are present they must agree. Malformed/negative/future positions produce the existing 400 INVALID_EVENT_CURSOR. A missing position means zero.
3. Take the per-owner stream-admission gate before the run lock, validate the retention floor/shared quota, and register a short authorized subscription/replay lease. This serializes quota additions across different runs/API replicas. An expired position receives 410 EVENTS_EXPIRED before headers. Enforce shared/per-process stream quotas with existing rate-limit semantics.
4. Repeatedly load ordered rows `seq > last_sent` limited by both 100 rows and 1 MiB encoded-frame bytes, close the DB session, then yield complete frames. Use stored frame sizes to bound loading. No separate replay-to-live pub/sub switch is required. Wake-up notifications are optional hints.
5. Renew the replay lease only while authorized and able to continue. Revalidate session/ownership at least every 15 seconds with an independent watchdog; bound blocked sends to five seconds in the development profile. Never retain a request-scoped DB session across yield/wait.
6. Terminal replay drains remaining rows and closes. Send failure, EOF, or observer abort closes only the observer. Neither closes the generation nor implies successful completion.

## Snapshot and cleanup semantics

Hydrate content/status using that assistant message's own watermark. A separately read run can be newer and cannot safely advance the hydration cursor. Replay/deduplicate after the message watermark; do not append from zero onto already hydrated partial text. The frontend's existing reconnect/polling policy does not submit a new turn.

Retain active-run events and at least 24 hours after terminal time. If rows through N are deleted, set `min_resume_after_seq=N` in the same transaction. `after < N` expires; `after == N` is valid; `after > last_event_seq` is invalid. Cleanup and preflight serialize on the run row; live replay leases protect unread retained terminal rows across batches. A subscriber with an expired lease stops/re-preflights; it cannot continue assuming deleted frames are available. Final run/message state remains independently available.

Before headers, errors use the existing JSON envelope/status. After headers, generation failures are durable run.failed events; lost subscriber authorization causes disconnect. Do not invent an auth-expired event or falsely emit run.completed to end the connection.

Required races: rollback after sequence allocation; snapshot older than run watermark; commit during catch-up; missed notification; cleanup during paged terminal replay; session revocation while send is blocked; reader pool saturation; partial failure/EOF; delayed obsolete producer. Each must preserve contiguous committed output and a truthful terminal snapshot.
