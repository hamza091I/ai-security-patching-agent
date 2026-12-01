"""Fill the knowledge base (with embeddings) from vulnerabilities_dataset.json and the rule catalog.

Safe to run again: existing CWEs are updated, not duplicated.
    python manage.py load_knowledge
"""
from django.core.management.base import BaseCommand

from scanner.analysis.catalog_rules import _DATA as CATALOG
from scanner.models import SecurityKnowledgeBase
from scanner.rag.embeddings import embed
from scanner.rag.vector_db import _load_records


class Command(BaseCommand):
    help = "Load security knowledge records and their vector embeddings into Postgres."

    def handle(self, *args, **options):
        records = {r["cwe_id"]: r for r in _load_records() if r["cwe_id"]}
        for cwe, title, _lang, _pattern, vulnerable, secure in CATALOG:
            records.setdefault(cwe, {"cwe_id": cwe, "title": title, "vulnerable_example": vulnerable,
                                     "secure_example": secure, "explanation": f"{title}. Prefer: {secure}"})
        for record in records.values():
            text = " ".join([record["title"], record["explanation"], record["vulnerable_example"]])
            SecurityKnowledgeBase.objects.update_or_create(
                cwe_id=record["cwe_id"],
                defaults={**{k: record[k][:200] if k == "title" else record[k] for k in
                             ("title", "vulnerable_example", "secure_example", "explanation")}, "embedding": embed(text)},
            )
        self.stdout.write(self.style.SUCCESS(f"Loaded {len(records)} knowledge records."))
