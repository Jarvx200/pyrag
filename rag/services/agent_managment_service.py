from rag.dto.agent_in_dots import CreateAgentDto,AgentQueryDto
from rag.models import Agent, IngressApiKey,ProviderModels,LLMProvider
from tenant_api.models import Company
from .querrying.querry_strategies import QuerryFactory,QuerryStrategy


class AgentService:
    def create_agent(self, companyId: int, createAgentDto: CreateAgentDto):
        agent = Agent.objects.create(
            name = createAgentDto.name,
            description = createAgentDto.description,
            ingress_key = None if createAgentDto.key_id == None else IngressApiKey.objects.get(id=createAgentDto.key_id), 
            egress_key = createAgentDto.egress_key,
            provider_model = ProviderModels.objects.get(id=createAgentDto.provider_model_id),
            company = Company.objects.get(id=companyId)
        )
        return agent

    def query_agent(self, company_id, agent_id, payload:AgentQueryDto):

        a = Agent.objects.get(id=agent_id)

        if not a:
            raise RuntimeError("Agent not found") # TODO: Replace

        agent_provider_model, egress_key = a.provider_model, a.egress_key

        qs : QuerryStrategy =  QuerryFactory.create_querry_strategy(provider=LLMProvider(agent_provider_model.provider), 
                                             model=agent_provider_model.model_name, 
                                             egress_key=a.egress_key 
                                            )

        res = qs.querryAgent(payload.text)

        return res