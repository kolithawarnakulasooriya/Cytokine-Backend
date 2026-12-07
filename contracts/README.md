# Frontend Contract Snapshot

`frontend/` is a byte-for-byte copy of the sibling Cytokine frontend's `contracts/` at commit `65d9061f41e63b3de1c5b853aaac22f230bba6de`, captured 2026-12-05. Baseline **`0.1.0-provisional.1`** remains provisional. Its acknowledgment array and scenario observations are preserved unchanged.

The 219 files include OpenAPI 3.1, six JSON Schema documents, baseline metadata, 194 fixture cases, 18 scenario fixtures, and their manifest. [upstream-lock.json](upstream-lock.json) pins every file with SHA-256 and inventories the 14 operations/six event variants. No frontend TypeScript clients or upstream Open WebUI code are vendored.

## Checks available now

From the backend root:

```bash
python3 scripts/check_contract_snapshot.py
python3 scripts/check_contract_snapshot.py --source ../Front-End/contracts
```

The first command validates file inventory/hashes, JSON readability/local references, operation/event/scenario inventory, and manifest links. The optional source comparison also detects added, removed, or changed frontend contract files. Neither command runs JSON Schema verdicts, compares arbitrary semantic compatibility, contacts services, or establishes review approval.

The actual frontend schema validator currently runs with `npm run contracts:check` from `Front-End/`; generated/compatibility checks use `contracts:check-generated` and `contracts:compat`. B00.3 creates independent Python schema/DTO/service conformance tests against this snapshot so backend CI does not depend on a sibling checkout.

## Updating the baseline

1. Identify the behavior/schema difference, affected frontend/backend task IDs, compatibility window, and actual reviewers. Preserve the previous immutable baseline/artifact for comparison.
2. Coordinate the authoritative frontend contract change through its [workflow](../../Front-End/docs/CONTRACT_WORKFLOW.md), updating OpenAPI, JSON schemas, valid/invalid examples, scenarios, mocks, generated clients, and consumers together. This repository's work does not authorize sibling edits by itself.
3. Review the exact source diff and run its schema/generated/compatibility checks. Structural comparison cannot prove session/idempotency/event/restart semantics; run the relevant behavioral tests.
4. Copy the complete reviewed source contract directory into `frontend/` without modifying its bytes. Regenerate lock metadata/hashes from that exact source revision, keeping a reviewed prior baseline available. Update the version/inventory expectations and affected backend DTOs/tests/docs intentionally. Do not update hashes simply to hide an accidental edit.
5. Run both snapshot checks, backend conformance/scenario tests, and coordinated frontend checks. Record actual acknowledgments and evidence; never synthesize a review entry from a passing command.

The `.invalid` schema IDs use `cytokine.invalid` as identifiers. Resolve registered local schemas without network fetches. Invalid fixture payloads are intentionally invalid **against a schema**; they remain readable JSON and must be rejected by the conformance validator.
