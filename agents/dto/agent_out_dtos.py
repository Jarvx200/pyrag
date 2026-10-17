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

@dataclass(frozen=True)
class AgentReplyDto:
    m_id: int
    content: str

@dataclass(frozen=True)
class CreateConversationDto:
    conv_id: int
    reply: AgentReplyDto



