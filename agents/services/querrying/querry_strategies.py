from abc import ABC,abstractmethod
from typing import Any
from google import genai
from agents.models import LLMProvider, MessageSender
from agents.services.agent_context.agent_contex import IAgentContext, Message
from asyncio import to_thread
from google.genai import types
from groq import AsyncGroq
from groq.types.chat import ChatCompletionMessageParam
from typing import cast


"""
REMINDER: Later we could allow strategy injection at runtime
"""

class QuerryStrategy(ABC):
    MAX_HISTORY_SIZE = 50
    def __init__(self,context:IAgentContext,model: str, eggress_key: str) -> None:
        super().__init__()
        self._context = context
        self._model = model
        self._eggress = eggress_key

    async def querryAgent(self, text:str) -> Message:
       

        last_message = await self._context.get_last()

        user_message = Message(
                id= last_message.id+1 if last_message else 0,
                sender=MessageSender.USER,
                content=text
        ) 
        await self._context.add(user_message)

        log = (await self._context.get_all())[:QuerryStrategy.MAX_HISTORY_SIZE]

        response = await self._call_model(user_message, log)



        ai_message = Message(
                id= user_message.id+1,
                sender=MessageSender.AGENT,
                content=response
        )
        
        await self._context.add(ai_message)

        return ai_message
        
    @abstractmethod
    async def _call_model(self, user_message:Message, log:list[Message]) -> str:
        pass
        

class QuerryGoogle(QuerryStrategy):

    def __init__(self, egress_key: str, model: str, context: IAgentContext) -> None:
        super().__init__(context=context, eggress_key=egress_key, model=model)
        self.__client = genai.client.AsyncClient(
            genai.client.BaseApiClient(
                api_key=self._eggress,
                http_options=types.HttpOptions(timeout=20_000),
            )
        ) # TODO: look if cachable

    async def _call_model(self, user_message:Message, log:list[Message]) -> str:

        response = await self.__client.models.generate_content(
            model=self._model,
            contents=str(user_message) + '\n'.join(str(l) for l in log) 
        )
        if response.text:
            return response.text
        raise RuntimeError("Model could not reply")

class QuerryGroq(QuerryStrategy):
    def __init__(self, egress_key: str, model: str, context: IAgentContext) -> None:
        super().__init__(context=context, model=model, eggress_key=egress_key)
        self.__client = AsyncGroq(
            api_key=self._eggress
        )

    async def _call_model(self, user_message: Message, log: list[Message]) -> str:
        log.append(user_message)
        messages : list[ChatCompletionMessageParam] = list(map(
            lambda m: cast(ChatCompletionMessageParam, {
                "role": "assistant" if m.sender == MessageSender.AGENT else "user",
                "content": m.content
            }),
            log 
        ))
        completion = await self.__client.chat.completions.create(
            model=self._model,
            messages=messages
        )
        if not completion.choices[0].message.content:
            raise RuntimeError("Model could not reply")
        
        return completion.choices[0].message.content
    
class QuerryFactory:

    __querry_provider_bind = { #TODO: Freeze
        LLMProvider.GOOGLE:QuerryGoogle,
        LLMProvider.GROQ:QuerryGroq
    }

    @classmethod
    def create_querry_strategy(cls, 
                               provider: LLMProvider, 
                               context: IAgentContext,
                               model: str,
                               egress_key: str,
                               ):
        if provider in QuerryFactory.__querry_provider_bind:
            return QuerryFactory.__querry_provider_bind[provider](egress_key=egress_key, 
                                                                  model=model,
                                                                  context=context
                                                                  )
        raise ValueError(f"[ ! ] {cls.__name__}: Invalid Provider!")
        
            
    