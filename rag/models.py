from dataclasses import dataclass

from django.db import models
from ninja import Schema

from agents.models import Agent
from tenant_api.models import Company


class RagStore(models.Model):
    name = models.CharField(max_length=64)
    description = models.TextField(blank=True)

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='rag_store')
    agents = models.ManyToManyField(Agent, null=True, blank=True, related_name='rag_store')

class DocumentTypes(models.TextChoices):
    PDF = "PDF", 'pdf'
    XLS = "XLS", 'xls'
    CSV = "CSV", 'csv'
    PHOTO = "PHOTO", 'photo'

class Document(models.Model):
    name = models.CharField(max_length=64)
    description = models.TextField(blank=True)
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    rag_store = models.ForeignKey(RagStore, on_delete=models.CASCADE)
    doc_type = models.CharField(max_length=32, choices=DocumentTypes.choices, default=DocumentTypes.PDF)

@dataclass(frozen=True)
class QdrantDocument(Schema):
    document_id: int
    company_id: int
    filename: str
    text: str
    chunk_index: int