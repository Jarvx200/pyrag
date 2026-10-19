from dataclasses import dataclass

from ninja import Schema


@dataclass(frozen=True)
class CreateRagStoreOutDto(Schema):
    id: int

@dataclass(frozen=True)
class GetRagStoreOutDto(Schema):
    id: int
    name: str
    description: str
    company_id: int

@dataclass(frozen=True)
class AddFileRagStoreOutDto(Schema):
    id: int
    file_name: str
