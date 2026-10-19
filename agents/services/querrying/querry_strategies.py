import asyncio
from abc import ABC,abstractmethod
from typing import Any
from google import genai
from qdrant_client.http.models import FieldCondition, MatchValue
from sentence_transformers import SentenceTransformer

from agents.models import LLMProvider, MessageSender
from agents.services.agent_context.agent_contex import IAgentContext, Message
from asyncio import to_thread
from qdrant_client.models import Filter
from google.genai import types
from groq import AsyncGroq
from groq.types.chat import ChatCompletionMessageParam
from typing import cast

from core.config.qdrant import get_qdrant
from rag.service.rag_store_service import RagStoreService

"""
REMINDER: Later we could allow strategy injection at runtime
"""
model = SentenceTransformer("all-MiniLM-L6-v2")

class QuerryStrategy(ABC):
    MAX_HISTORY_SIZE = 50
    def __init__(self,context:IAgentContext,
                 model: str,
                 eggress_key: str,
                 rag_collections: list[int],
                 company_id: int,
                 ) -> None:
        super().__init__()
        self._context = context
        self._model = model
        self._eggress = eggress_key
        self._rag_collections = rag_collections
        self._company_id = company_id

    async def __get_relevant_context(self, text):
        qdrant = get_qdrant()
        qv = await asyncio.to_thread(
            lambda: model.encode(text).tolist()
        )

        responses = []
        for c in self._rag_collections:
            response = await qdrant.query_points(
                collection_name=RagStoreService.qdrant_collection_key(company_id=self._company_id, store_id=c),
                query=qv,
                limit=5,
                with_payload=True,
            )
            for h in response.points:
                responses.append(h.payload.get("text", ""))
        return responses

    async def querryAgent(self, text:str) -> Message:
        user_message = await self._context.add(text, MessageSender.USER)

        context = await self.__get_relevant_context(text)

        log = (await self._context.get_all())[:QuerryStrategy.MAX_HISTORY_SIZE]

        response = await self._call_model(user_message, log, context)

        ai_message = await self._context.add(response, MessageSender.AGENT)

        return ai_message
        
    @abstractmethod
    async def _call_model(self, user_message:Message, log:list[Message], context: list[str]) -> str:
        pass
        

class QuerryGoogle(QuerryStrategy):

    def __init__(self, egress_key: str, model: str, context: IAgentContext,  rag_collections: list[int],
                 company_id: int,) -> None:
        super().__init__(context=context, eggress_key=egress_key, model=model, rag_collections=rag_collections, company_id=company_id)
        self.__client = genai.client.AsyncClient(
            genai.client.BaseApiClient(
                api_key=self._eggress,
                http_options=types.HttpOptions(timeout=20_000),
            )
        ) # TODO: look if cachable

    async def _call_model(self, user_message:Message, log:list[Message], context: list[str]) -> str:

        response = await self.__client.models.generate_content(
            model=self._model,
            contents=str(user_message) + '\n'.join(str(l) for l in log)  + '\n'.join(context),
        )
        if response.text:
            return response.text
        raise RuntimeError("Model could not reply")

class QuerryGroq(QuerryStrategy):
    def __init__(self, egress_key: str, model: str, context: IAgentContext, rag_collections: list[int],
                 company_id: int, ) -> None:
        super().__init__(context=context, model=model, eggress_key=egress_key, rag_collections=rag_collections, company_id=company_id)
        self.__client = AsyncGroq(
            api_key=self._eggress
        )

    async def _call_model(self, user_message: Message, log: list[Message], context: list[str]) -> str:
        log.append(user_message)
        messages : list[ChatCompletionMessageParam] = list(map(
            lambda m: cast(ChatCompletionMessageParam, {
                "role": "assistant" if m.sender == MessageSender.AGENT else "user",
                "content": m.content + '\n'.join(context)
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
                               company_id: int,
                               rag_collections: list[int],
                               ):
        if provider in QuerryFactory.__querry_provider_bind:
            return QuerryFactory.__querry_provider_bind[provider](egress_key=egress_key, 
                                                                  model=model,
                                                                  context=context,
                                                                  company_id=company_id,
                                                                  rag_collections=rag_collections
                                                                  )
        raise ValueError(f"[ ! ] {cls.__name__}: Invalid Provider!")
        
            
    