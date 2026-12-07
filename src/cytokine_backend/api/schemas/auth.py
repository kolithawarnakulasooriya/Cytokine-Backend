from pydantic import Field

from cytokine_backend.api.schemas.base import NonEmpty, PublicModel, UTCDateTime


class User(PublicModel):
    id: NonEmpty
    username: NonEmpty
    display_name: str


class SessionView(PublicModel):
    user: User
    csrf_token: NonEmpty = Field(repr=False)
    idle_expires_at: UTCDateTime
    absolute_expires_at: UTCDateTime


class CsrfResponse(PublicModel):
    csrf_token: NonEmpty = Field(repr=False)


class LoginRequest(PublicModel):
    username: NonEmpty
    password: NonEmpty = Field(repr=False)


class EmptyObject(PublicModel):
    pass


class MutationHeaders(PublicModel):
    origin: NonEmpty = Field(alias="Origin", json_schema_extra={"format": "uri"})
    csrf_token: NonEmpty = Field(alias="X-CSRF-Token", repr=False)
