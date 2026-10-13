from abc import ABC,abstractmethod
from google import genai
from rag.models import LLMProvider, MessageSender
from rag.services.agent_context.agent_contex import IAgentContext, Message
from asyncio import to_thread
from google.genai import types



"""
REMINDER: Later we could allow strategy injection at runtime
"""

class QuerryStrategy(ABC):
    MAX_HISTORY_SIZE = 50
    def __init__(self,context:IAgentContext) -> None:
        super().__init__()
        self._context = context
    
    async def querryAgent(self, text:str) -> Message:
       

        last_message = await self._context.get_last()

        user_message = Message(
                id= last_message.id if last_message else 0,
                sender=MessageSender.USER,
                content=text
        ) 
        await self._context.add(user_message)
        log = (await self._context.get_all())[:QuerryStrategy.MAX_HISTORY_SIZE]

        response = await self._call_model(text + "\n".join(log))



        ai_message = Message(
                id= user_message.id+1,
                sender=MessageSender.AGENT,
                content=response
        )
        
        await self._context.add(ai_message)

        return ai_message
        
    @abstractmethod
    async def _call_model(self, text) -> str:
        pass
        

class QuerryGoogle(QuerryStrategy):

    def __init__(self, egress_key: str, model: str, context: IAgentContext) -> None:
        super().__init__(context=context)
        self.__client = genai.client.AsyncClient(
            genai.client.BaseApiClient(
                api_key=egress_key,
                http_options=types.HttpOptions(timeout=20_000),
            )
        ) # TODO: look if cachable
        self.__model = model

    async def _call_model(self, text) -> str:
        response = await self.__client.models.generate_content(
            model=self.__model,
            contents=text
        )
        if response.text:
            return response.text
        raise RuntimeError("Model could not reply")

class QuerryFactory:

    __querry_provider_bind = { #TODO: Freeze
        LLMProvider.GOOGLE:QuerryGoogle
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
        
            
    