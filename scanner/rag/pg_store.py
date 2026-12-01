"""Knowledge search with pgvector: nearest neighbours by cosine distance."""
from django.db import DatabaseError
from pgvector.django import CosineDistance

from scanner.models import SecurityKnowledgeBase
from scanner.rag.embeddings import embed
from scanner.rag.vector_db import KnowledgeStore

FIELDS = ("cwe_id", "title", "vulnerable_example", "secure_example", "explanation")


class PgVectorKnowledgeStore(KnowledgeStore):
    def __init__(self, fallback):
        self.fallback = fallback
        self.records = fallback.records

    @staticmethod
    def is_ready():
        try:
            return SecurityKnowledgeBase.objects.filter(embedding__isnull=False).exists()
        except DatabaseError:
            return False

    def count(self):
        return SecurityKnowledgeBase.objects.count()

    def search(self, query, n_results=3, cwe_id=None):
        rows = []
        wanted = str(cwe_id or "").upper()
        if wanted:
            exact = SecurityKnowledgeBase.objects.filter(cwe_id=wanted).values(*FIELDS).first()
            if exact:
                rows.append({**exact, "score": 1.0, "match": "exact_cwe"})
        if query and len(rows) < n_results:
            nearest = (SecurityKnowledgeBase.objects.exclude(cwe_id=wanted).filter(embedding__isnull=False)
                       .annotate(distance=CosineDistance("embedding", embed(query)))
                       .order_by("distance").values(*FIELDS, "distance")[: n_results])
            rows += [{**{k: r[k] for k in FIELDS}, "score": round(1 - float(r["distance"]), 4), "match": "embedding"} for r in nearest]
        return rows[: max(0, int(n_results))] or self.fallback.search(query, n_results, cwe_id)

    def lookup(self, cwe_id, query=""):
        results = self.search(query, n_results=1, cwe_id=cwe_id)
        return results[0] if results else None
