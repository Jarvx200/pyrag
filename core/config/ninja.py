from ninja_extra import NinjaExtraAPI
from agents.controllers import agent_controller


api = NinjaExtraAPI(
    app_name="PyRAG",
    description="Rag-as-a-Service application!",
    docs_url="/docs",
)

api.register_controllers(agent_controller.AgentController)

