from ninja_extra import (
    ControllerBase,
    api_controller,
    http_delete,
    http_get,
    http_patch,
    http_post,
)

from agents.dto.agent_in_dots import CreateAgentDto, AgentQueryDto, PatchAgentDto
from agents.dto.agent_out_dtos import (
    AgentCreatedDto,
    AgentReplyDto,
    CompanyAgentDto,
    CreateConversationDto,
    GetConversationDto,
    GetConversationsDto,
)
from agents.dto.provider_in_dtos import ProviderModelDto
from agents.services.agent_managment_service import AgentService


@api_controller("/agent", tags=["Agents"])
class AgentController(ControllerBase):

    def __init__(self, agent_service: AgentService) -> None:
        super().__init__()
        self.__agent_service = agent_service

    @http_get("/providers", tags=["Providers"], response={200: list[str]})
    def get_providers(self):
        return self.__agent_service.get_providers()

    @http_get("/providers/{provider}/models", tags=["Providers"], response={200: list[ProviderModelDto]})
    def get_provider_models(self, provider: str):
        models = self.__agent_service.get_provider_models(provider)
        return [ProviderModelDto(model_id, name, slug) for model_id, name, slug in models]

    @http_get("/company/{company_id}", tags=["Agents"], response={200: list[CompanyAgentDto]})
    def get_company_agents(self, company_id: int):
        return [
            CompanyAgentDto(
                id=a.pk,
                name=a.name,
                description=a.description,
                active=a.active,
                provider_company=a.provider_model.provider,
                slug=a.provider_model.model_name,
            )
            for a in self.__agent_service.get_company_agents(company_id)
        ]

    @http_patch("/company/{company_id}/agent/{agent_id}", tags=["Agents"], response={204: None})
    def update_agent(self, company_id: int, agent_id: int, payload: PatchAgentDto):
        self.__agent_service.patch_agent(company_id, agent_id, payload)
        return 204, None

    @http_delete("/company/{company_id}/agent/{agent_id}", tags=["Agents"], response={204: None})
    def delete_agent(self, company_id: int, agent_id: int):
        self.__agent_service.delete_agent(company_id, agent_id)
        return 204, None

    @http_post("/company/{company_id}", tags=["Agents"], response={201: AgentCreatedDto})
    def create_agent(self, company_id: int, payload: CreateAgentDto):
        agent = self.__agent_service.create_agent(company_id, payload)
        return 201, AgentCreatedDto(agent.pk)

    @http_post(
        "/company/{company_id}/agent/{agent_id}/query/{conv_id}",
        tags=["Conversations"],
        response={200: AgentReplyDto},
    )
    async def query_agent(
        self,
        company_id: int,
        agent_id: int,
        conv_id: int,
        payload: AgentQueryDto,
    ):
        r_mes = await self.__agent_service.query_agent(company_id, agent_id, conv_id, payload)
        return AgentReplyDto(r_mes.conv_order, r_mes.content)

    @http_post(
        "/company/{company_id}/agent/{agent_id}/query",
        tags=["Conversations"],
        response={201: CreateConversationDto},
    )
    async def create_conversation(
        self, company_id: int, agent_id: int, payload: AgentQueryDto
    ):
        r_mes, new_conversation = await self.__agent_service.create_conversation(company_id, agent_id, payload)
        return 201, CreateConversationDto(
            conv_id=new_conversation.pk,
            reply=AgentReplyDto(r_mes.conv_order, r_mes.content),
        )

    @http_get(
        "/company/{company_id}/agent/{agent_id}/conv/{conv_id}",
        tags=["Conversations"],
        response={200: list[GetConversationDto]},
    )
    async def get_conversation(self, company_id: int, agent_id: int, conv_id: int):
        conversation = await self.__agent_service.get_conversation(company_id, agent_id, conv_id)
        messages = [ GetConversationDto(id=c.conv_order, sender=c.sender, content=c.content) for c in conversation ]
        return messages

    @http_get(
        "/company/{company_id}/agent/{agent_id}/conversations",
        tags=["Conversations"],
        response={200: list[GetConversationsDto]},
    )
    def get_conversations(self, company_id: int, agent_id: int):
        conversations = self.__agent_service.get_conversations(company_id, agent_id)
        return [GetConversationsDto(c.id, c.start_date, title=(c.title if c.title else "Unnamed")) for c in conversations]


    @http_post(
        "/company/{company_id}/agent/{agent_id}/store/{store_id}",
        tags=["Knowledge Connections"],
        response={204: None},
    )
    def add_store_agent(self, company_id: int, agent_id: int, store_id: int):
        self.__agent_service.add_rag_store(company_id, agent_id, store_id)
        return 204, None

    @http_delete(
        "/company/{company_id}/agent/{agent_id}/store/{store_id}",
        tags=["Knowledge Connections"],
        response={204: None},
    )
    def delete_store_agent(self, company_id: int, agent_id: int, store_id: int):
        self.__agent_service.delete_store(company_id, agent_id, store_id)
        return 204, None


        
