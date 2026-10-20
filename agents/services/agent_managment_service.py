import datetime

from agents.dto.agent_in_dots import CreateAgentDto,AgentQueryDto, PatchAgentDto
from agents.models import Agent, IngressApiKey,ProviderModels,LLMProvider,Conversation
from rag.models import RagStore
from tenant_api.models import Company
from .querrying.querry_strategies import QuerryFactory,QuerryStrategy
from agents.services.agent_context.agent_contex import AgentRedisContext, IAgentContext, ReadCacheDoubleWriteDecorator, \
    AgentDbContext
from agents.services.agent_context.agent_conv_dtos import Message
from core.config.redis import get_redis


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

    async def __get_agent_context(self, agent_id: int, conversation_id: int ) -> IAgentContext:
        cont :IAgentContext = ReadCacheDoubleWriteDecorator(
          agent_id=agent_id,
          conversation_id=conversation_id,
          cache_context=AgentRedisContext(
              rclient=get_redis(),
              conversation_id=conversation_id,
              agent_id=agent_id,
          ),
          db_context=AgentDbContext(
              conversation_id, agent_id
          )
        )

        return cont



       

        
    async def query_agent(self, company_id:int, agent_id:int, conversation_id:int ,payload:AgentQueryDto):

        a = ( 
            await Agent.objects.select_related("provider_model") # stop django from lazy sync fk preload
            .aget(id=agent_id)
        )
        if not a:
            raise RuntimeError("Agent not found") # TODO: Replace

        agent_provider_model, egress_key = a.provider_model, a.egress_key
        rag_stores = [ int(rag_id) async for rag_id in a.rag_store.values_list("id",flat=True) ]

        
        context = await self.__get_agent_context(agent_id, conversation_id)
        qs : QuerryStrategy =  QuerryFactory.create_querry_strategy(provider=LLMProvider(agent_provider_model.provider),
                                             model=agent_provider_model.model_slug, 
                                             egress_key=a.egress_key,
                                             context=context,
                                             company_id=company_id,
                                             rag_collections=rag_stores
                                            )

        res = await qs.querryAgent(payload.text)

        return res

    async def create_conversation(self, company_id: int, agent_id: int, payload: AgentQueryDto):
        new_conversation = await Conversation.objects.acreate(
            agent_id=agent_id,
            start_date=datetime.datetime.now(),
        )
        c_id = new_conversation.id

        res = await self.query_agent(company_id=company_id, agent_id=agent_id, conversation_id=c_id, payload=payload)

        new_conversation.title = res.content[:32]
        await new_conversation.asave()

        return res, new_conversation

    def get_company_agents(self, companyId: int ):
        return Agent.objects.select_related('provider_model').filter(company=companyId)

    def patch_agent(self, companyId: int, agentId:int , payload:PatchAgentDto):
        agent = Agent.objects.get(id=agentId, company_id=companyId)
        updates = {
            key: value for key, value in {
                "name": payload.name,
                "description": payload.description,
                "active": payload.active,
                "ingress_key_id": payload.ingress_key,
                "provider_model_id": payload.provider_model,
                "egress_key": payload.egress_key,
            }.items() if value is not None
        }
        for field, value in updates.items():
            setattr(agent, field, value)
        if updates:
            agent.save(update_fields=list(updates))

    def delete_agent(self, company_id: int, agent_id: int):
        Agent.objects.filter(id=agent_id, company_id=company_id).delete()

    def add_rag_store(self, company_id, agent_id, store_id):
        RagStore.objects.aget(id=store_id)

        a = Agent.objects.get(id=agent_id)
        a.rag_store.add(store_id)
        return

    def get_providers(self):
        return list(ProviderModels.objects.values_list('provider', flat=True).distinct())

    def get_provider_models(self, provider: str):
        return list(ProviderModels.objects.filter(provider=provider).values_list('id', 'model_name', 'model_slug'))

    async def get_conversation(self, company_id, agent_id, conv_id):
        context = await self.__get_agent_context(agent_id, conv_id)
        return await context.get_all()

    def get_conversations(self, company_id, agent_id):
        return list(Conversation.objects.filter(agent_id=agent_id))

    def delete_store(self, company_id, agent_id, store_id):
        agent = Agent.objects.get(id=agent_id, company_id=company_id)
        agent.rag_store.remove(store_id)