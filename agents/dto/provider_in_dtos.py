from dataclasses import dataclass


@dataclass(frozen=True)
class ProviderModelDto:
    id: int
    model_name: str
    model_slug: str