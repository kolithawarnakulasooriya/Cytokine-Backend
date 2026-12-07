# Feature Contracts

Phase 1 design, 2026-12-06. This directory binds the implementation plan to the existing Cytokine contracts; it creates **no alternate browser baseline**. All contracts here describe implementation targets, not available endpoints or commands.

| Artifact | Purpose |
| --- | --- |
| [bindings.json](bindings.json) | Machine-readable operation/schema/task bindings and pinned source identity |
| [http.md](http.md) | Fourteen browser operations, auth/error/persistence obligations |
| [events.md](events.md) | Six committed event types, stream/recovery/retention behavior |
| [worker.md](worker.md) | Internal durable execution/authority/provider contract |
| [operations.md](operations.md) | Proposed operator CLI, configuration, health, and rollout boundaries |

The public source remains [OpenAPI](../../../contracts/frontend/openapi.yaml), [schema/fixture manifest](../../../contracts/frontend/examples/manifest.json), and [upstream lock](../../../contracts/upstream-lock.json), version **0.1.0-provisional.1**. Acknowledgments remain unchanged and provisional. Structural/behavior differences require [the coordinated workflow](../../../contracts/README.md); a feature design does not approve an API change.

Backend contract tests should consume those root files directly. Do not copy/loosen schemas or regenerate the sibling frontend client from a different feature-level description. `bindings.json` is a mapping aid; it cannot supersede the original schema or express all behavioral guarantees.

Required conformance includes all 194 fixture verdicts and all 18 separately executed scenario obligations. Bodyless logout-204 cases have no payload schema; event-stream success is a string representation plus independently validated framed events. Explicitly enable UUID/date-time formats and register local references without fetching `cytokine.invalid` from the network.
