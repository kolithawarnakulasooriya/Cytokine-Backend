from typing import Annotated, Literal

from pydantic import Field

from cytokine_backend.api.schemas.base import (
    NonEmpty,
    NonNegativeInt,
    PositiveInt,
    PublicModel,
    UTCDateTime,
    UuidText,
)


class Chat(PublicModel):
    id: NonEmpty
    title: str = Field(max_length=80)
    model_id: NonEmpty
    version: PositiveInt
    active_run_id: str | None
    created_at: UTCDateTime
    updated_at: UTCDateTime


class MessageBase(PublicModel):
    id: NonEmpty
    chat_id: NonEmpty
    sequence: PositiveInt
    content: str
    created_at: UTCDateTime
    updated_at: UTCDateTime


class UserMessage(MessageBase):
    client_message_id: UuidText
    role: Literal["user"]
    status: Literal["complete"]
    model_id: None
    run_id: None
    last_event_seq: None


class AssistantMessage(MessageBase):
    client_message_id: None
    role: Literal["assistant"]
    status: Literal["pending", "streaming", "complete", "failed", "cancelled"]
    model_id: NonEmpty
    run_id: NonEmpty
    last_event_seq: NonNegativeInt


Message = Annotated[UserMessage | AssistantMessage, Field(discriminator="role")]


class ChatPage(PublicModel):
    items: list[Chat]
    next_cursor: str | None


class MessagePage(PublicModel):
    items: list[Message]
    next_before: str | None


class CreateChatRequest(PublicModel):
    model_id: NonEmpty


class UpdateChatModelRequest(CreateChatRequest):
    expected_version: PositiveInt


class SubmitTurnRequest(UpdateChatModelRequest):
    client_message_id: UuidText
    content: str = Field(max_length=32000, pattern=r"\S")
