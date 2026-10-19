from ninja_extra import NinjaExtraAPI
from agents.controllers import agent_controller
from rag.controller.rag_store_controller import RagCorpusController

api = NinjaExtraAPI(
    app_name="PyRAG",
    description="Rag-as-a-Service application!",
    docs_url="/docs",
)

api.register_controllers(agent_controller.AgentController)
api.register_controllers(RagCorpusController)

