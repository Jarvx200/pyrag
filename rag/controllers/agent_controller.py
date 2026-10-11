from ninja_extra import api_controller, ControllerBase, http_get


@api_controller("/agent", tags=["Agents"])
class AgentController(ControllerBase):

    @http_get("/{companyId}")



