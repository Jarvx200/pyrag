from ninja import UploadedFile
from ninja_extra import (
    ControllerBase,
    api_controller,
    http_delete,
    http_get,
    http_patch,
    http_post,
)

from rag.controller.dto import RagStoreInDto, RagStoreOutDto
from rag.service.rag_store_service import RagStoreService

@api_controller("/rag", tags=["RAG Stores"])
class RagCorpusController(ControllerBase):

    def __init__(self, rag_store_service: RagStoreService):
        self.__rag_store_service = rag_store_service

    @http_post("/{company_id}/store", tags=["RAG Stores"], response={201: RagStoreOutDto.CreateRagStoreOutDto})
    async def create_store(self, company_id: int, payload: RagStoreInDto.CreateRagStoreInDto):
        store = await self.__rag_store_service.create_store(company_id, payload)
        return 201, RagStoreOutDto.CreateRagStoreOutDto(store.id)

    @http_get("/{company_id}/store/{store_id}", tags=["RAG Stores"], response={200: RagStoreOutDto.GetRagStoreOutDto})
    def get_store(self, company_id: int, store_id: int):
        store = self.__rag_store_service.get_store(store_id=store_id)
        return RagStoreOutDto.GetRagStoreOutDto(
            id=store.pk,
            name=store.name,
            description=store.description,
            company_id=company_id,
        )

    @http_patch("/{company_id}/store/{store_id}", tags=["RAG Stores"], response={204: None})
    def update_store(
        self,
        company_id: int,
        store_id: int,
        payload: RagStoreInDto.PatchRagStoreInDto,
    ):
        self.__rag_store_service.update_store(company_id, store_id, payload)
        return 204, None

    @http_delete("/{company_id}/store/{store_id}", tags=["RAG Stores"], response={204: None})
    async def delete_store(self, company_id: int, store_id: int):
        await self.__rag_store_service.delete_store(company_id, store_id)
        return 204, None


    @http_post("/company/{company_id}/store/{store_id}/upload", tags=["RAG Documents"], response={201: RagStoreOutDto.AddFileRagStoreOutDto})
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

    @http_get("/company/{company_id}/stores", tags=["RAG Stores"], response={200: list[RagStoreOutDto.GetRagStoreOutDto]})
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

    @http_get("/company/{company_id}/agent/{agent_id}/stores", tags=["RAG Stores"], response={200: list[RagStoreOutDto.GetRagStoreOutDto]})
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


    @http_get("/company/{company_id}/agent/{agent_id}/stores/count", tags=["RAG Stores"], response={200: int})
    def get_agent_store_count(self, company_id: int, agent_id: int):
        a_stores = self.__rag_store_service.get_agent_stores(company_id, agent_id)
        return a_stores.count()
