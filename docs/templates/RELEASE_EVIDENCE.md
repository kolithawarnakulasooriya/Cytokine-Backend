# Release Evidence Template

Use for one real candidate. Empty fields and this template do not approve [release gates](../Release.md).

| Field | Observed value / evidence |
| --- | --- |
| Version / label / date | |
| Release owner and authorized environment | |
| Backend API / worker source and immutable artifacts | |
| Python / dependency lock / container / build environment | |
| Database engine / migration revision / backup rehearsal | |
| Frontend source / static artifact / toolchain | |
| Reviewed API/event baseline / SHA lock | |
| Actual model IDs / redacted provider configuration revision | |
| Edge/host configuration revision | |
| B00–B05 and I01–I04 evidence | |
| Unit / contract / PostgreSQL / process-fault results | |
| Actual inference / two-user / HTTPS / browser results | |
| Queue / first-token / cancellation / capacity measurements | |
| Upgrade / compatible previous artifacts / rollback rehearsal | |
| Known defects / limits / deferred F and R items | |
| Actual deployment decision / time / operator | |
| Post-rollout or rollback smoke result | |

Keep unrun gates open. Redact secrets/content; use configuration identities rather than values. A mock-backed demo or a documentation baseline cannot be entered as a live release.
