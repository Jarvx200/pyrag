from ninja import Schema, Field
from typing import Optional
from dataclasses import dataclass
from agents.models import LLMProvider

@dataclass(frozen=True)
class CreateAgentDto(Schema):
    name: str = Field(min_length=3, max_length=128)
    description: Optional[str]
    key_id: Optional[int]
    egress_key : str
    provider_model_id : int

@dataclass(frozen=True)
class AgentQueryDto(Schema):
    text: str

@dataclass(frozen=True)
class PatchAgentDto(Schema):
    name: str | None = None
    description: str | None = None
    active: bool | None = None
    ingress_key: int | None = None
    provider_model: int | None = None
    egress_key: str | None = None
