# B00 contract harness evidence

Date: 2026-12-06. Execution T019/T022/T025, source B00.1 local audit and B00.3
harness, frontend T00/B00 prerequisite. Authoritative baseline remains
`0.1.0-provisional.1`, frontend source revision
`65d9061f41e63b3de1c5b853aaac22f230bba6de`. The root snapshot and lock are unchanged.

Implemented a six-resource local Draft 2020-12 registry, explicit UUID/date-time
formats, and the frontend's catalog-default/accepted-identity semantic checks.
Unknown schema IDs fail without network retrieval. Typed request/response DTOs
preserve snake_case, wrappers, required nulls, strict scalar/version behavior and
all six discriminated event variants. They register no unfinished HTTP operation.

Observed commands:

```bash
uv run --locked pytest tests/contract -q
python3 scripts/check_contract_snapshot.py --source ../Front-End/contracts
```

397 contract tests passed in the full green checkpoint: 194 schema-case verdicts
(97 valid/97 invalid), 190 typed fixture cases, four strict-integer cases, three
binding/inventory checks and six harness/format/error-enum guards. Two bodyless
logout cases and two literal-string stream cases use their explicit manifest
rules rather than pretending they are ordinary JSON objects. Valid DTO output is
rechecked against the authoritative local schema, retaining required null keys.

The initial always-valid test scaffold produced all 97 expected negative-case
failures before the graph was implemented. Missing schema files, missing/drifted
snapshot bytes, unknown IDs, invalid UUID/date-time formats and error-enum drift
are explicit failures. The six schemas, 14 OpenAPI operation bindings and 18
scenario IDs remain exact. All 219 files match the locked frontend source.

The 18 scenario files still contain `observed: false`; reading them is inventory,
not login, ownership, restart or replay evidence. All 14 successful browser
operations remain unavailable at this health-only stage. No joint contract
acknowledgment, actual provider or frontend live conformance is claimed.
