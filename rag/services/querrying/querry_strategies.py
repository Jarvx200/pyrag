from abc import ABC,abstractmethod
from google import genai
from rag.models import LLMProvider


"""
REMINDER: Later we could allow strategy injection at runtime
"""

class QuerryStrategy(ABC):
    @abstractmethod
    def querryAgent(self, text:str) -> str:
        pass

class QuerryGoogle(QuerryStrategy):
    def __init__(self, egress_key: str, model: str) -> None:
        super().__init__()
        self.__client = genai.client.Client(api_key=egress_key) # TODO: look if cachable
        self.__model = model

    def querryAgent(self, text: str) -> str:
        response = self.__client.models.generate_content(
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
                               model: str,
                               egress_key: str 
                               ):
        if provider in QuerryFactory.__querry_provider_bind:
            return QuerryFactory.__querry_provider_bind[provider](egress_key=egress_key, model=model)
        raise ValueError(f"[ ! ] {cls.__name__}: Invalid Provider!")
        
            
    