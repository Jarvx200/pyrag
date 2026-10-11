from ninja import Schema
from dataclasses import dataclass


@dataclass(frozen=True)
class AgentCreatedDto:
    id : int



