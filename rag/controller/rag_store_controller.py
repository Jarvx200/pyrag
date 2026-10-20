from ninja import UploadedFile
from ninja_extra import api_controller, ControllerBase, http_post, http_get

from rag.controller.dto import RagStoreOutDto, RagStoreInDto
from rag.service.rag_store_service import RagStoreService

@api_controller("/rag", tags=["Rag"])
class RagCorpusController(ControllerBase):

    def __init__(self, rag_store_service: RagStoreService):
        self.__rag_store_service = rag_store_service

    @http_post("/{company_id}/store", tags=["Store"], response={201: RagStoreOutDto.CreateRagStoreOutDto})
    async def create_store(self, company_id: int, payload: RagStoreInDto.CreateRagStoreInDto):
        store = await self.__rag_store_service.create_store(company_id, payload)
        return RagStoreOutDto.CreateRagStoreOutDto(store.id)

    @http_get("/{company_id}/store/{store_id}", tags=["Store"])
    def get_store(self, company_id: int, store_id: int):
        store = self.__rag_store_service.get_store(store_id=store_id)
        return RagStoreOutDto.GetRagStoreOutDto(
            id=store.pk,
            name=store.name,
            description=store.description,
            company_id=company_id,
        )


    @http_post("/company/{company_id}/store/{store_id}/upload", tags=["Corpus"], response={201: RagStoreOutDto.CreateRagStoreOutDto})
    async def upload_document(self,
                document: UploadedFile,
                company_id: int,
                store_id: int
                ):
        u_doc = await self.__rag_store_service.upload_to_store(document, company_id, store_id)
        return RagStoreOutDto.AddFileRagStoreOutDto(
            id=u_doc.pk,
            file_name=u_doc.name,
        )

    @http_get("/company/{company_id}/stores", tags=['Store'], response={200: list[RagStoreOutDto.GetRagStoreOutDto]})
    def get_stores(self, company_id: int):
        rag_stores = self.__rag_store_service.get_company_stores(company_id)
        store_dtos = []
        for rs in rag_stores:
            store_dtos.append(RagStoreOutDto.GetRagStoreOutDto(
                id=rs.pk,
                name=rs.name,
                description=rs.description,
                company_id=company_id,
            ))

        return store_dtos

    @http_get("/company/{company_id}/agent/{agent_id}/stores")
    def get_agent_stores(self, company_id: int, agent_id: int):
        a_stores = self.__rag_store_service.get_agent_stores(company_id, agent_id)
        store_dtos = []

        for rs in a_stores:
            store_dtos.append(RagStoreOutDto.GetRagStoreOutDto(
                id=rs.pk,
                name=rs.name,
                description=rs.description,
                company_id=company_id,
            ))

        return store_dtos


    @http_get("/company/{company_id}/agent/{agent_id}/stores/count", response={200:int})
    def get_agent_store_count(self, company_id: int, agent_id: int):
        a_stores = self.__rag_store_service.get_agent_stores(company_id, agent_id)
        return a_stores.count()
