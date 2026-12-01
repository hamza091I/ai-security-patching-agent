"""Extra context for a scan: knowledge-base matches, and an optional AI second opinion.

The AI is advisory only. It never adds, removes or changes the real findings.
"""
from django.conf import settings

from scanner.providers.llm import OllamaProvider
from scanner.rag.rag_engine import SecurityRAGEngine


def knowledge_matches(findings):
    engine = SecurityRAGEngine()
    return {"backend": type(engine.store).__name__, "knowledge_base_size": engine.store.count(),
            "findings": engine.enrich_findings(findings[:25])}


def ai_advisory(code, outcome, wanted=False):
    if not (wanted or settings.ENABLE_LLM_SCAN):
        return {"status": "disabled", "findings": []}
    hints = [item["rag_suggested_fix"] for item in knowledge_matches(outcome["findings"])["findings"] if item["rag_suggested_fix"]]
    return OllamaProvider().analyze(code, language=outcome["language"], retrieved_context=hints)
