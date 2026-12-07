import json
from typing import Any

import pytest
from pydantic import TypeAdapter, ValidationError

from cytokine_backend.api.schemas import auth, chats, errors, events, models, runs
from tests.helpers.contracts import GRAPH, MANIFEST, SNAPSHOT

TYPES: dict[str, Any] = {
    "User": auth.User,
    "SessionView": auth.SessionView,
    "CsrfResponse": auth.CsrfResponse,
    "LoginRequest": auth.LoginRequest,
    "EmptyObject": auth.EmptyObject,
    "MutationHeaders": auth.MutationHeaders,
    "Chat": chats.Chat,
    "UserMessage": chats.UserMessage,
    "AssistantMessage": chats.AssistantMessage,
    "Message": chats.Message,
    "ChatPage": chats.ChatPage,
    "MessagePage": chats.MessagePage,
    "CreateChatRequest": chats.CreateChatRequest,
    "UpdateChatModelRequest": chats.UpdateChatModelRequest,
    "SubmitTurnRequest": chats.SubmitTurnRequest,
    "ApiError": errors.ApiError,
    "RunError": errors.RunError,
    "Model": models.Model,
    "ModelCatalog": models.ModelCatalog,
    "Run": runs.Run,
    "RunResponse": runs.RunResponse,
    "AcceptedTurn": runs.AcceptedTurn,
    "run_started": events.RunStarted,
    "message_delta": events.MessageDelta,
    "message_completed": events.MessageCompleted,
    "run_completed": events.RunCompleted,
    "run_failed": events.RunFailed,
    "run_cancelled": events.RunCancelled,
    "RunEvent": events.RunEvent,
}
CASES = [
    case
    for case in MANIFEST["cases"]
    if case["schema_ref"] and case["schema_ref"] != "literal:string"
]


@pytest.mark.parametrize("case", CASES, ids=lambda case: case["id"])
def test_dtos_match_fixtures_and_preserve_required_nulls(case: dict[str, Any]) -> None:
    reference = case["schema_ref"]
    adapter: TypeAdapter[Any] = TypeAdapter(TYPES[reference.rsplit("/", 1)[-1]])
    payload = (SNAPSHOT / case["payload_file"]).read_text()
    if case["expected"] == "invalid":
        with pytest.raises(ValidationError):
            adapter.validate_json(payload)
    else:
        value = adapter.validate_json(payload)
        outgoing = json.loads(adapter.dump_json(value, by_alias=True))
        assert GRAPH.valid(reference, outgoing)
        assert set(outgoing) == set(json.loads(payload))


@pytest.mark.parametrize("value", [True, "1", 1.0, 0])
def test_expected_version_has_strict_integer_semantics(value: object) -> None:
    with pytest.raises(ValidationError):
        chats.UpdateChatModelRequest.model_validate(
            {"model_id": "approved", "expected_version": value}
        )
