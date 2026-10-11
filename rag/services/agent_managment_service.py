from rag.dto.agent_in_dots import CreateAgentDto
from rag.models import Agent, IngressApiKey
from tenant_api.models import Company


class AgentService:
    def create_agent(self, companyId: int, createAgentDto: CreateAgentDto):
        agent = Agent.objects.create(
            name = createAgentDto.name,
            description = createAgentDto.description,
            ingress_key = None if createAgentDto.keyId == None else IngressApiKey.objects.get(id=createAgentDto.keyId), 
            egress_key = createAgentDto.egress_key,
            provider = createAgentDto.provider,
            company = Company.objects.get(id=companyId)
        )
        return agent