from dataclasses import dataclass


@dataclass(frozen=True)
class ProviderModelDto:
    model_name: str
    model_slug: str