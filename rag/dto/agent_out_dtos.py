from ninja import Schema
from dataclasses import dataclass


@dataclass(frozen=True)
class AgentCreatedDto:
    id : int

@dataclass(frozen=True)
class CompanyAgentDto:
    id: int 
    name: str
    description: str
    provider_company: str
    slug: str



