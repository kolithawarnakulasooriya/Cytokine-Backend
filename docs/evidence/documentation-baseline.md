# Documentation Baseline Evidence

Date: 2026-12-05, America/Chicago. Delivery label: **documentation and contract baseline**. No backend application, database, account, running worker, live inference connection, release tag, deployment, or approval was created by this work.

## Inputs and observed boundaries

- Backend target: `/Users/kolithawarnakulasooriya/Projects/Cytokine/Back-End`, empty directory and not a Git repository at initial inspection.
- Open WebUI reference: commit `0666e59d26a4d056e0bacee41742486badd71cf8`; working tree clean. Reviewed relevant auth/session, chat/message, DB/migration, provider, task/event, dependency, and license boundaries. No upstream runtime was started.
- Frontend source: commit `65d9061f41e63b3de1c5b853aaac22f230bba6de`; reviewed English docs, executable contracts, consumer/mock boundaries, task mapping, and live acceptance scope. Existing untracked Sinhala docs preserved; no sibling changes made.
- Preserved frontend contract: `0.1.0-provisional.1`, 219 files, 163,710 bytes. SHA-256 inventory in [the lock](../../contracts/upstream-lock.json). Baseline review acknowledgments and scenario observations remain unchanged.

## Checks

| Command / scope | Observed result |
| --- | --- |
| `npm run contracts:check` in the existing frontend | Passed: 14 operations, six events, 194 cases, 18 scenarios, provisional baseline; validates its static executable contract, not live service behavior |
| `npm run contracts:check-generated` in the existing frontend | Passed: generated definitions are current; no generation/write performed |
| `npm run contracts:compat` in the existing frontend | Passed with `initial-adoption`; this is not proof of compatibility with an older deployed backend |
| `python3 scripts/check_contract_snapshot.py` | Passed: 219 pinned files, 14 operation IDs, six event types, 194 case references, 18 scenarios; integrity/inventory only |
| `python3 scripts/check_contract_snapshot.py --source ../Front-End/contracts` | Passed: every copied contract byte matches the local frontend source |
| `python3 scripts/check_docs.py` | Passed: 16 Markdown files, 92 file links, 31 unique backend tasks; five capabilities/live task gates/14 operations/six events/18 scenarios mapped |
| Negative checks against disposable copies | Passed: byte drift, frontend source drift, broken internal links, and undefined task references each returned nonzero; restored snapshot passed |
| Portable copy without sibling repositories | Passed: internal documentation verification works and unavailable external sibling links are explicitly reported |

The snapshot checker was adjusted during verification for the existing manifest's bodyless logout-204 cases and literal-string stream cases. No contract file or expected fixture verdict was changed. Application unit/HTTP/PostgreSQL/restart/live suites are **not implemented or run here**. No frontend build or full UI suite was rerun for this documentation task. External documentation links in Architecture support design choices, not local runtime compatibility evidence.

## Remaining work

All B00–B05/I01–I04 implementation and live acceptance items in [Tasks](../Tasks.md) remain unchecked. Begin with contract decisions and Python foundation. Actual identity/provisioning, tenant policy, provider aliases/limits, infrastructure/edge, named owners, capacities, and release approval remain explicit pending decisions.
