import asyncio

from click.decorators import R
from qdrant_client.conversions.common_types import VectorParams, Distance
from qdrant_client.http.models import PointStruct

from agents.models import Agent
from core.config.qdrant import get_qdrant
from rag.controller.dto import RagStoreInDto
from rag.controller.dto.RagStoreInDto import CreateRagStoreInDto, PatchRagStoreInDto
from rag.models import RagStore, Document, QdrantDocument
from rag.service.document_parser.document_parser import DocumentParserStrategy, DocumentParserStrategyFactory
from sentence_transformers import SentenceTransformer
from qdrant_client.models import Distance

from tenant_api.models import Company


class RagStoreService:

    __embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

    @staticmethod
    def qdrant_collection_key(company_id: int, store_id: int):
        return f"RAG-{company_id}-{store_id}"

    async def create_store(self, company_id: int, payload: CreateRagStoreInDto) -> RagStore:
        qdrant = get_qdrant()
        store = await RagStore.objects.acreate(name=payload.name, description=payload.description, company_id=company_id)

        collection_name = RagStoreService.qdrant_collection_key(company_id, store.pk)
        if await qdrant.collection_exists(collection_name):
            raise RuntimeError(f"RagStore with name {payload.name} already exists")

        await qdrant.create_collection(
            collection_name=collection_name,
            vectors_config= VectorParams (
                size=384,
                distance=Distance.DOT,
            )
        )

        return store

    def get_store(self, store_id)->RagStore:
        store = RagStore.objects.get(pk=store_id)
        return store

    def update_store(self, company_id: int, store_id: int, payload: PatchRagStoreInDto):
        store = RagStore.objects.get(id=store_id, company_id=company_id)
        updates = {
            key: value for key, value in {
                "name": payload.name,
                "description": payload.description,
            }.items() if value is not None
        }
        for field, value in updates.items():
            setattr(store, field, value)
        if updates:
            store.save(update_fields=list(updates))

    async def delete_store(self, company_id: int, store_id: int):
        store = await RagStore.objects.aget(id=store_id, company_id=company_id)
        qdrant = get_qdrant()
        collection_name = self.qdrant_collection_key(company_id, store_id)
        if await qdrant.collection_exists(collection_name):
            await qdrant.delete_collection(collection_name)
        await store.adelete()

    async def upload_to_store(self, document, company_id: int, store_id: int):
        qdrant = get_qdrant()

        mime, dps = DocumentParserStrategyFactory.create_strategy(document)

        p_doc = await Document.objects.acreate(name=document.name,
                                description="",
                                company_id=company_id,
                                rag_store_id=store_id,
                                doc_type=mime)


        doc_text = [await dps.parse_document(document)]

        embeddings = await asyncio.to_thread(RagStoreService.__embedding_model.encode, doc_text)

        # single chunk for test, in the future it will be sent to celery
        points = [
            PointStruct(
                id=int(p_doc.id),
                vector=vector,
                payload=QdrantDocument(
                    document_id=int(p_doc.id),
                    company_id=company_id,
                    filename=document.name,
                    text=chunk,
                    chunk_index=idx,
                ).model_dump()
            )
            for idx, (chunk, vector) in enumerate(zip(doc_text, embeddings))
        ]

        await qdrant.upsert(
            collection_name=RagStoreService.qdrant_collection_key(company_id, store_id),
            points=points,
            wait=True,
        )

        return p_doc

    def get_company_stores(self, company_id):
        c = Company.objects.prefetch_related('rag_store').get(pk=company_id)
        return c.rag_store.all()

    def get_agent_stores(self, company_id, agent_id):
        a = Agent.objects.prefetch_related('rag_store').get(pk=agent_id)
        return a.rag_store.all()









