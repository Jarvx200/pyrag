from ninja_extra import NinjaExtraAPI


api = NinjaExtraAPI(
    app_name="PyRAG",
    description="Rag-as-a-Service application!",
    docs_url="/docs",
)

api.auto_discover_controllers()

