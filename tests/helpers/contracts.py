"""Immutable local-only JSON Schema graph and frontend semantic rules."""

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT = ROOT / "contracts/frontend"
MANIFEST: dict[str, Any] = json.loads((SNAPSHOT / "examples/manifest.json").read_text())


class SchemaGraph:
    def __init__(self, snapshot: Path = SNAPSHOT) -> None:
        self.snapshot = snapshot
        paths = sorted((snapshot / "schemas").glob("*.json"))
        if len(paths) != 6:
            raise ValueError("Exactly six local contract schemas are required")
        resources: list[tuple[str, Resource[Any]]] = []
        for path in paths:
            document = json.loads(path.read_text())
            Draft202012Validator.check_schema(document)
            resources.append((document["$id"], Resource.from_contents(document)))
        if len({uri for uri, _ in resources}) != 6:
            raise ValueError("Schema IDs must be unique")
        # Default retrieval fails closed. No remote schema retrieval hook is registered.
        self.registry: Registry[Any] = Registry().with_resources(resources)
        self.formats = FormatChecker()
        assert "uuid" in self.formats.checkers and "date-time" in self.formats.checkers

    def valid(self, reference: str, payload: object) -> bool:
        uri = (
            reference
            if reference.startswith("https:")
            else ("https://cytokine.invalid/schemas/" + reference)
        )
        validator = Draft202012Validator(
            {"$ref": uri},
            registry=self.registry,
            format_checker=self.formats,
        )
        if not validator.is_valid(payload):
            return False
        if not isinstance(payload, dict):
            return True
        if reference.endswith("/ModelCatalog") and payload["default_model_id"] is not None:
            return any(
                item["id"] == payload["default_model_id"] and item["available"]
                for item in payload["items"]
            )
        if reference.endswith("/AcceptedTurn"):
            chat, run = payload["chat"], payload["run"]
            user, assistant = payload["user_message"], payload["assistant_message"]
            return bool(
                chat["id"] == run["chat_id"] == user["chat_id"] == assistant["chat_id"]
                and assistant["id"] == run["assistant_message_id"]
                and assistant["run_id"] == run["id"]
                and assistant["model_id"] == run["model_id"]
            )
        return True


GRAPH = SchemaGraph()


def case_verdict(case: dict[str, Any]) -> bool:
    reference = case["schema_ref"]
    if reference is None:
        return case["absent_content"] is True
    payload = json.loads((SNAPSHOT / case["payload_file"]).read_text())
    if reference == "literal:string":
        return isinstance(payload, str)
    return GRAPH.valid(reference, payload)
