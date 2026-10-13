from ninja_extra import api_controller, ControllerBase,http_post,http_get,http_patch
from agents.dto.agent_in_dots import CreateAgentDto, AgentQueryDto, PatchAgentDto
from agents.dto.agent_out_dtos import AgentCreatedDto, CompanyAgentDto
from agents.services.agent_managment_service import AgentService
from typing import cast


@api_controller("/agent", tags=["Agents"])
class AgentController(ControllerBase):

    def __init__(self, agent_service:AgentService) -> None:
        super().__init__()
        self.__agent_service = agent_service

    @http_get("/{companyId}", response={200:list[CompanyAgentDto]})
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

    @http_patch("/{companyId}", response={200:None})
    def update_company_agent(self, companyId: int, agentId: int, payload: PatchAgentDto):
        self.__agent_service.patch_agent(companyId, agentId, payload)

    @http_post("/{companyId}", response={201:AgentCreatedDto})
    def create_agent(self, companyId: int, payload: CreateAgentDto):
        agent = self.__agent_service.create_agent(companyId, payload)
        return 201, AgentCreatedDto(agent.pk)

    @http_post("/{companyId}/{agentId}/query/{conversationId}")
    async def query_agent(self, companyId: int, 
                    agentId: int, 
                    conversationId: int,
                    payload: AgentQueryDto
                    ):
        return {"res":await self.__agent_service.query_agent(companyId, agentId, conversationId, payload) }


        
        
        
