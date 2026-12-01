"""The security knowledge base the RAG helper searches.

Each record has a 256-number embedding stored with pgvector, so "find fixes
similar to this code" is a fast nearest-neighbour query inside Postgres.
"""
from django.db import models
from pgvector.django import HnswIndex, VectorField

EMBEDDING_SIZE = 256


class SecurityKnowledgeBase(models.Model):
    cwe_id = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=200)
    vulnerable_example = models.TextField()
    secure_example = models.TextField()
    explanation = models.TextField()
    embedding = VectorField(dimensions=EMBEDDING_SIZE, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            HnswIndex(name="kb_embedding_hnsw", fields=["embedding"], m=16, ef_construction=64, opclasses=["vector_cosine_ops"]),
        ]
