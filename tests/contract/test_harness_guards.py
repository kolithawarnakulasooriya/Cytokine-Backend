import hashlib
import json
from pathlib import Path
from typing import Any

import pytest
from referencing.exceptions import Unresolvable

from cytokine_backend.domain.errors import ERROR_POLICY, ErrorCode
from tests.helpers.contracts import GRAPH, ROOT, SNAPSHOT, SchemaGraph


def assert_snapshot(snapshot: Path) -> None:
    lock = json.loads((ROOT / "contracts/upstream-lock.json").read_text())
    actual = {
        path.relative_to(snapshot).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in snapshot.rglob("*")
        if path.is_file()
    }
    if actual != lock["sha256"]:
        raise ValueError("Contract bytes are missing, changed or extra")


def test_entire_snapshot_matches_pin() -> None:
    assert_snapshot(SNAPSHOT)


def test_missing_and_drifted_snapshots_cannot_pass(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="six"):
        SchemaGraph(tmp_path)
    with pytest.raises(ValueError, match="Contract bytes"):
        assert_snapshot(tmp_path)
    (tmp_path / "openapi.yaml").write_text("drift")
    with pytest.raises(ValueError, match="Contract bytes"):
        assert_snapshot(tmp_path)


def test_unknown_schema_never_downloads_from_network() -> None:
    with pytest.raises(Unresolvable):
        GRAPH.valid("https://unregistered.invalid/private-schema.json", {})


@pytest.mark.parametrize(
    "reference,payload",
    [
        (
            "auth.schema.json#/$defs/SessionView",
            {
                "user": {"id": "u", "username": "u", "display_name": ""},
                "csrf_token": "token",
                "idle_expires_at": "yesterday",
                "absolute_expires_at": "2026-13-06T00:00:00Z",
            },
        ),
        (
            "chats.schema.json#/$defs/SubmitTurnRequest",
            {
                "client_message_id": "not-a-uuid",
                "content": "hello",
                "model_id": "model",
                "expected_version": 1,
            },
        ),
    ],
)
def test_formats_are_explicitly_enforced(reference: str, payload: dict[str, Any]) -> None:
    assert not GRAPH.valid(reference, payload)


def test_error_code_policy_matches_both_authoritative_enums() -> None:
    definitions = json.loads((SNAPSHOT / "schemas/errors.schema.json").read_text())["$defs"]
    assert {code.value for code in ErrorCode} == set(ERROR_POLICY)
    assert {code.value for code in ErrorCode} == set(
        definitions["RunError"]["properties"]["code"]["enum"]
    )
    assert {code.value for code in ErrorCode} == set(
        definitions["ApiError"]["properties"]["error"]["properties"]["code"]["enum"]
    )
