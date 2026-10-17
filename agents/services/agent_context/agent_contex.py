from core import config
# Maybe redis is overkill, wal may be enough if no frequent querrying but requires lifecycle mgmt
from .agent_conv_dtos import Message
from abc import ABC, abstractmethod
from typing import cast, Awaitable, override
import asyncio
from redis.asyncio import Redis
import agents.models as db_models


class IGettableContext(ABC):
    @abstractmethod
    async def get_all(self) -> list[Message]:
        pass

    @abstractmethod
    async def get_last(self) -> Message | None:
        pass

class IMessageAddableContext(ABC):
    @abstractmethod
    async def add_message(self, message:Message):
        pass

class IDecorableContext(IGettableContext, IMessageAddableContext, ABC):
    pass

class IAgentContext(IGettableContext):

    def __init__(self, conversation_id:int, agent_id: int) -> None:
        super().__init__()
        self._conversation_id = conversation_id
        self._agent_id = agent_id

    @abstractmethod
    async def add(self, content: str, author: db_models.MessageSender)->Message: # Can be turned to template method
        pass

    async def _new_message(self, content: str, author: db_models.MessageSender) -> Message:
        last_message = await self.get_last()
        new_message = Message(
            conv_order=last_message.conv_order + 1 if last_message else 0,
            content=content,
            sender=author,
        )
        return new_message


class AgentRedisContext(IAgentContext, IMessageAddableContext):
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

    async def add(self, content:str, author: db_models.MessageSender) -> Message:
        new_message = await self._new_message(content, author)
        await self .__rclient.zadd(self.__key(), {str(new_message):new_message.conv_order})
        return new_message

    async def add_message(self, message: Message):
        await self.__rclient.zadd(self.__key(), {str(message):message.conv_order})

    async def get_all(self)->list[Message]:
        messages = await cast(Awaitable[list[str]], self.__rclient.zrange(self.__key(), 0, -1))
        return list(map(lambda m_str: Message.from_str(m_str.strip()), messages))

    async def get_last(self)->Message | None :
        m_str = await cast(Awaitable[str],  self.__rclient.zrevrange(self.__key(), 0,0))
        if not m_str:
            return None
        return Message.from_str(m_str[0].strip())




class AgentDbContext(IAgentContext, IMessageAddableContext):
    def __init__(self, conversation_id: int, agent_id: int) -> None:
        super().__init__(conversation_id, agent_id)

    async def add(self, content: str, author: db_models.MessageSender)->Message:
        new_message = await self._new_message(content, author)
        await db_models.Message.objects.acreate(
            sender=new_message.sender,
            content=new_message.content,
            conversation_id=self._conversation_id,
        )
        return new_message

    async def add_message(self, message: Message):
        await db_models.Message.objects.acreate(
            sender=message.sender,
            conv_order=message.conv_order,
            content=message.content,
            conversation_id=self._conversation_id,
        )

    async def get_all(self)->list[Message]:
        mes_l : list[Message] = []

        async for m in db_models.Message.objects.filter(conversation_id=self._conversation_id).order_by('id'):
            mes_l.append(Message(
                conv_order = m.pk,
                sender=db_models.MessageSender(m.sender),
                content=m.content,
            ))

        return mes_l

    async def get_last(self)->Message | None :
        l_mess : db_models.Message | None = await db_models.Message.objects.filter(conversation_id=self._conversation_id).order_by('id').alast()
        if l_mess:
            return Message(
                conv_order = l_mess.conv_order,
                sender = db_models.MessageSender(l_mess.sender),
                content = l_mess.content,
            )
        return None


class ReadCacheDoubleWriteDecorator(IAgentContext):
    def __init__(self, conversation_id: int, agent_id: int,
                 cache_context: IDecorableContext,
                 db_context: IDecorableContext
                 ) -> None:
        super().__init__(conversation_id, agent_id)
        self.__cache_context = cache_context
        self.__db_context = db_context

    async def add(self, content: str, author: db_models.MessageSender)->Message:
        new_message = await self._new_message(content, author)

        await self.__db_context.add_message(new_message)
        await self.__cache_context.add_message(new_message)


        return new_message


    async def get_all(self):
        cached = await self.__cache_context.get_all()
        if cached:
            return cached

        db_m = await self.__db_context.get_all()
        for m in db_m:
            await self.__cache_context.add_message(m)

        return db_m

    async def get_last(self):
        cached = await self.__cache_context.get_last()

        if cached:
            return cached

        db_m = await self.__db_context.get_last()

        if db_m:
            await self.__cache_context.add_message(db_m)

        return db_m









