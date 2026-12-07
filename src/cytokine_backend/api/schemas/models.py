from pydantic import model_validator

from cytokine_backend.api.schemas.base import NonEmpty, PositiveInt, PublicModel


class Capabilities(PublicModel):
    chat: bool
    streaming: bool


class Model(PublicModel):
    id: NonEmpty
    name: NonEmpty
    provider: str
    available: bool
    context_window: PositiveInt | None
    capabilities: Capabilities


class ModelCatalog(PublicModel):
    items: list[Model]
    default_model_id: str | None

    @model_validator(mode="after")
    def valid_default(self) -> ModelCatalog:
        if self.default_model_id is not None and not any(
            item.id == self.default_model_id and item.available for item in self.items
        ):
            raise ValueError("Catalog default must reference an available authorized model")
        return self
