from typing import Literal

from pydantic import model_validator

from cytokine_backend.api.schemas.base import NonEmpty, NonNegativeInt, PublicModel, UTCDateTime
from cytokine_backend.api.schemas.chats import AssistantMessage, Chat, UserMessage
from cytokine_backend.api.schemas.errors import RunError


class Run(PublicModel):
    id: NonEmpty
    chat_id: NonEmpty
    assistant_message_id: NonEmpty
    model_id: NonEmpty
    status: Literal["queued", "running", "cancelling", "completed", "failed", "cancelled"]
    last_event_seq: NonNegativeInt
    error: RunError | None
    created_at: UTCDateTime
    updated_at: UTCDateTime

    @model_validator(mode="after")
    def valid_error_state(self) -> Run:
        if (self.status == "failed") != (self.error is not None):
            raise ValueError("Only a failed run must carry an error")
        return self


class RunResponse(PublicModel):
    run: Run


class AcceptedTurn(PublicModel):
    chat: Chat
    user_message: UserMessage
    assistant_message: AssistantMessage
    run: Run

    @model_validator(mode="after")
    def consistent_identities(self) -> AcceptedTurn:
        if not (
            self.chat.id
            == self.run.chat_id
            == self.user_message.chat_id
            == self.assistant_message.chat_id
            and self.assistant_message.id == self.run.assistant_message_id
            and self.assistant_message.run_id == self.run.id
            and self.assistant_message.model_id == self.run.model_id
        ):
            raise ValueError("Accepted turn identities do not agree")
        return self
