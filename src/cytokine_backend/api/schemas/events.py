from typing import Annotated, Literal

from pydantic import Field

from cytokine_backend.api.schemas.base import NonEmpty, PositiveInt, PublicModel
from cytokine_backend.api.schemas.errors import RunError


class EventBase(PublicModel):
    run_id: NonEmpty
    seq: PositiveInt


class RunStarted(EventBase):
    type: Literal["run.started"]


class MessageDelta(EventBase):
    type: Literal["message.delta"]
    message_id: NonEmpty
    delta: str


class MessageCompleted(EventBase):
    type: Literal["message.completed"]
    message_id: NonEmpty
    content: str


class RunCompleted(EventBase):
    type: Literal["run.completed"]
    message_id: NonEmpty
    chat_version: PositiveInt


class RunFailed(EventBase):
    type: Literal["run.failed"]
    message_id: NonEmpty
    error: RunError


class RunCancelled(EventBase):
    type: Literal["run.cancelled"]
    message_id: NonEmpty
    chat_version: PositiveInt


RunEvent = Annotated[
    RunStarted | MessageDelta | MessageCompleted | RunCompleted | RunFailed | RunCancelled,
    Field(discriminator="type"),
]
