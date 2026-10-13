
# Maybe redis is overkill, wal may be enough if no frequent querrying but requires lifecycle mgmt
from .agent_conv_dtos import Message
from abc import ABC, abstractmethod
from typing import cast, Awaitable
import asyncio
from redis.asyncio import Redis


class IAgentContext(ABC):

    def __init__(self, conversation_id:int, agent_id: int) -> None:
        super().__init__()
        self._conversation_id = conversation_id
        self._agent_id = agent_id

    @abstractmethod
    async def add(self, mess:Message):
        pass

    @abstractmethod
    async def get_all(self) -> list[Message]:
        pass

    @abstractmethod 
    async def get_last(self) -> Message | None :
        pass

# TODO: seggreg deser

class AgentRedisContext(IAgentContext):
    __PREFIX = "CONVO"
    def __init__(self,
                 rclient:Redis,
                 conversation_id:int,
                 agent_id:int
                 ) -> None:
        super().__init__(conversation_id, agent_id)
        self.__rclient = rclient

    def __key(self) -> str:
        return f"{AgentRedisContext.__PREFIX}:{self._agent_id}:{self._conversation_id}"
        
    async def add(self, mess: Message):
        await cast(Awaitable[int], 
                   self .__rclient.zadd(self.__key(), {str(mess):mess.id}))

    async def get_all(self)->list[Message]:
        messages = await cast(Awaitable[list[str]], self.__rclient.zrange(self.__key(), 0, -1))
        return list(map(lambda m_str: Message.from_str(m_str.strip()), messages))

    async def get_last(self)->Message | None :
        m_str = await cast(Awaitable[str],  self.__rclient.zrevrange(self.__key(), 0,0))
        if not m_str:
            return None
        return Message.from_str(m_str[0].strip())


        




    