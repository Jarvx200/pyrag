from dataclasses import asdict

from ninja_extra import api_controller, ControllerBase, http_post, http_get, http_patch, http_delete
from agents.dto.agent_in_dots import CreateAgentDto, AgentQueryDto, PatchAgentDto
from agents.dto.agent_out_dtos import AgentCreatedDto, CompanyAgentDto, AgentReplyDto, CreateConversationDto, \
    GetConversationDto, GetConversationsDto
from agents.dto.provider_in_dtos import ProviderModelDto
from agents.services.agent_managment_service import AgentService
from typing import cast


@api_controller("/agent", tags=["Agents"])
class AgentController(ControllerBase):

    def __init__(self, agent_service:AgentService) -> None:
        super().__init__()
        self.__agent_service = agent_service

    @http_get('/providers', response={200:list[str]})
    def get_providers(self):
        return self.__agent_service.get_providers()

    @http_get('/providers/{provider}/models', response={200:list[ProviderModelDto]})
    def get_providers_models(self, provider: str):
        models = self.__agent_service.get_provider_models(provider)
        return [ProviderModelDto(model_id, name, slug) for model_id, name, slug in models]

    @http_get("/company/{companyId}", response={200:list[CompanyAgentDto]})
    def get_company_agents(self, companyId: int):
        agents : list[CompanyAgentDto] = list(map(
            lambda a: CompanyAgentDto(
                id=a.pk,
                name=a.name,
                description=a.description,
                provider_company=a.provider_model.provider,
                slug=a.provider_model.model_name
            ),
            self.__agent_service.get_company_agents(companyId) 
        ))
        return agents

    @http_patch("/company/{companyId}", response={200:None})
    def update_company_agent(self, companyId: int, agentId: int, payload: PatchAgentDto):
        self.__agent_service.patch_agent(companyId, agentId, payload)

    @http_post("/company/{companyId}", response={201:AgentCreatedDto})
    def create_agent(self, companyId: int, payload: CreateAgentDto):
        agent = self.__agent_service.create_agent(companyId, payload)
        return 201, AgentCreatedDto(agent.pk)

    # mark 200
    @http_post("/company/{company_id}/agent/{agent_id}/query/{conv_id}")
    async def query_agent(self, 
                    company_id: int, 
                    agent_id: int, 
                    conv_id: int,
                    payload: AgentQueryDto,
                    ):
        r_mes = await self.__agent_service.query_agent(company_id, agent_id, conv_id, payload)
        return asdict(AgentReplyDto(r_mes.conv_order, r_mes.content))

    @http_post("/company/{company_id}/agent/{agent_id}/query")
    async def create_conversation(self,
                                company_id: int,
                                agent_id: int,   
                                payload: AgentQueryDto
                                ):
        r_mes, new_conversation = await self.__agent_service.create_conversation(company_id, agent_id, payload)
        return asdict(CreateConversationDto(conv_id=new_conversation.pk, reply=AgentReplyDto(r_mes.conv_order, r_mes.content)))

    @http_get("/company/{company_id}/agent/{agent_id}/conv/{conv_id}", response={200:list[GetConversationDto]})
    async def get_conversation(self,
                               company_id: int,
                               agent_id: int,
                               conv_id: int,
                               ):
        conversation = await self.__agent_service.get_conversation(company_id, agent_id, conv_id)
        messages = [ GetConversationDto(id=c.conv_order, sender=c.sender, content=c.content) for c in conversation ]
        return messages

    @http_get("/company/{company_id}/agent/{agent_id}/conversations", response={200:list[GetConversationsDto]})
    def get_conversations(self,
                                company_id: int,
                                agent_id: int,
                                ):
        conversations = self.__agent_service.get_conversations(company_id, agent_id)
        return [GetConversationsDto(c.id, c.start_date, title=(c.title if c.title else "Unnamed")) for c in conversations]


    @http_post("/company/{company_id}/agent/{agent_id}/store/{store_id}")
    def add_store_agent(self, company_id: int, agent_id: int, store_id: int):
        self.__agent_service.add_rag_store(company_id, agent_id, store_id)
        return 200

    @http_delete("/company/{company_id}/agent/{agent_id}/store/{store_id}")
    def delete_store_agent(self, company_id: int, agent_id: int, store_id: int):
        self.__agent_service.delete_store(company_id, agent_id, store_id)
        return 200


        
