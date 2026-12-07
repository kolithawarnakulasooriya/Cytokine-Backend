# Backend Agent Coding Workflow

Status: documentation/contract baseline. The [task list](Tasks.md) defines implementation; [AGENTS.md](../AGENTS.md) supplies repository rules. The first coding work is B00.1/B00.2, not a wholesale import of Open WebUI.

## 1. Start a task

1. Read README, Architecture, this guide, the selected task, its frontend mapping, and relevant contract schemas/examples. Check [decisions](INTEGRATION_DECISIONS.md) and [release scope](Release.md).
2. Inspect the actual working tree before changing files. This directory was not a Git repository at baseline creation; do not claim a branch/commit/PR exists. Follow the user's repository workflow when Git is established, and preserve unrelated changes.
3. Select a ready subtask and identify exact files, acceptance behavior, dependencies, and checks. Keep shared schema/config/lock changes sequential. Do not create unrelated infrastructure or future product features.
4. Proceed using the documented provisional baseline when appropriate. If an external answer is needed, record the gap, continue independent work, and distinguish local acceptance from the blocked live gate. Never invent owner signoff or deployment details.

## 2. Implement a vertical increment

Use thin route handlers, explicit public DTOs, transaction-owning services, and narrow provider/persistence interfaces. New persistence comes with reviewed Alembic changes. New public behavior comes with schema/fixture alignment and meaningful HTTP/state tests. Do not return empty successful placeholders for unfinished operations.

For auth/concurrency/durability changes, write behavioral tests covering success and the relevant denial/race/failure before declaring completion. Unit tests use controlled time/provider doubles; concurrency/restart evidence uses actual PostgreSQL and separate processes. Avoid tests that simply duplicate implementation statements or bless snapshots without assertions about behavior.

Do not import source/configuration from the reference checkout or share its DB. Before any upstream source reuse, record provenance/terms/dependencies in [reference analysis](REFERENCE_ANALYSIS.md). Keep copied frontend contract files immutable until a coordinated revision; do not loosen schemas to make a failing implementation pass.

## 3. Commands by stage

Available now, from `Back-End/`:

```bash
python3 scripts/check_contract_snapshot.py
python3 scripts/check_contract_snapshot.py --source ../Front-End/contracts
python3 scripts/check_docs.py
```

These scripts need only the Python standard library. They verify hashes, JSON/reference inventory, operation/event/task coverage, and local Markdown links. Full JSON Schema and HTTP conformance are B00.3 work.

Proposed application commands, **unavailable until B00.2 implements and verifies them**:

| Command | Required result |
| --- | --- |
| `uv sync --locked --all-groups` | Install the recorded graph; fail if lock is stale |
| `uv run ruff check .` | Static lint without rewriting files |
| `uv run ruff format --check .` | Formatting check |
| `uv run mypy src` | Typed package validation, if mypy is the selected checker |
| `uv run pytest tests/unit` | Domain/config/provider behavior with no live resources |
| `uv run pytest tests/contract` | DTO/response/event conformance and fixture verdicts |
| `uv run pytest tests/integration` | Isolated PostgreSQL HTTP/concurrency/process-death suite; fail if DB missing |
| `uv run alembic upgrade head` | Explicit forward migration against an intentionally selected DB |

B00.2 must document actual API/worker entrypoints, local DB startup, port bindings, test DB safeguards, and settings loading in README. Do not guess them from the target tree. Never point migration/reset tests at a shared or production DB. Test settings must identify a disposable database explicitly.

The existing frontend's `npm run contracts:check`, `contracts:check-generated`, and `contracts:compat` remain frontend commands. Run them in its directory without regenerating files for a read-only check. For backend frontend-integration testing, use `npm run dev` with a configured `CYTOKINE_BFF_ORIGIN`, then the documented live suites once an authorized HTTPS test environment exists. Do not use `dev:mock` as backend acceptance.

## 4. Review and evidence

Run the narrow checks justified by the change, plus required contract/migration checks where affected. Before a candidate, run every release gate. Record command, environment, result, artifact, scope, and limitations using [task evidence](templates/TASK_EVIDENCE.md). Preserve failed/blocked results and explain what they leave unproved.

Update the selected backend task only when its acceptance is met. Do not edit frontend checkboxes or its reviewer-owned requirements/release approvals as a side effect. Provide evidence and request the owning workflow to reconcile them when authorized. Stable task IDs and file casing are part of the handoff contract.

Final handoff includes changed behavior/files, backend/frontend task IDs, commands actually run/results, contract/migration impact, and remaining dependencies. Do not claim a test, commit, service restart, tag, deployment, or live approval occurred unless observed.
