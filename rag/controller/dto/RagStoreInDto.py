from dataclasses import dataclass

from ninja import Schema


@dataclass(frozen=True)
class CreateRagStoreInDto(Schema):
    name: str
    description: str

class PatchRagStoreInDto(Schema):
    name: str | None = None
    description: str | None = None