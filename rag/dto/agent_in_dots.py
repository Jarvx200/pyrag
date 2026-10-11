from ninja import Schema, Field
from typing import Optional
from dataclasses import dataclass
from rag.models import LLMProvider

@dataclass(frozen=True)
class CreateAgentDto(Schema):
    name: str = Field(min_length=3, max_length=128)
    description: Optional[str]
    keyId: Optional[int]
    egress_key : str
    provider : LLMProvider = LLMProvider.GOOGLE  