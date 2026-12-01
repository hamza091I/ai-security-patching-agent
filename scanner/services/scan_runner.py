"""Run a scan and save it. The instant scan endpoint and the job worker both use this."""
import time

from django.db import transaction

from scanner.analysis.security_scanner import full_security_scan
from scanner.models import CodeScan, VulnerabilityReport
from scanner.patching.finding_patches import attach_patches
from scanner.patching.patcher import propose_patch
from scanner.services import stats_cache

SEVERITIES = {"CRITICAL", "HIGH", "MEDIUM", "LOW"}
# Which engines run for each language the user can pick in the UI.
ENGINES_FOR = {
    "python": ["ast", "bandit", "extended"],
    "javascript": ["javascript", "extended"],
    "typescript": ["javascript", "extended"],
    "iac": ["extended"],
}


def summarize(findings, duration_ms=None):
    counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    for finding in findings:
        severity = str(finding.get("severity", "low")).lower()
        if severity in counts:
            counts[severity] += 1
    summary = {
        "total_findings": len(findings),
        "severity_counts": counts,
        "languages": sorted({str(f["language"]) for f in findings if f.get("language")}),
        "engines": sorted({str(f["engine"]) for f in findings if f.get("engine")}),
    }
    if duration_ms is not None:
        summary["duration_ms"] = duration_ms
    return summary


def run_scan(code, filename, engines=None):
    """Scan code and build fix proposals. Never runs the submitted code."""
    started = time.perf_counter()
    result = full_security_scan(code=code, filename=filename, engines=engines)
    findings = result["all_findings"]
    for finding in findings:
        if finding.get("language") in ("", "text", None):
            finding["language"] = result["language"]
    syntax_error = next((f for f in findings if f.get("cwe_id") == "SYNTAX"), None)
    patch = {"patched_code": code, "changes": [], "validation": {}} if syntax_error else propose_patch(code, filename)
    if not syntax_error:
        attach_patches(code, patch["patched_code"], findings)
    duration_ms = round((time.perf_counter() - started) * 1000, 1)
    hits = {}
    for finding in findings:
        for engine in finding.get("detected_by") or [finding.get("engine")]:
            hits[engine] = hits.get(engine, 0) + 1
    return {
        "language": result["language"],
        "findings": findings,
        "engine_hits": hits,
        "syntax_error": syntax_error,
        "patch": patch,
        "engines": {
            "ast": len(result["ast_findings"]),
            "bandit": len(result["bandit_findings"]),
            "javascript": len(result["javascript_findings"]),
            "extended": len(result["extended_findings"]),
        },
        "duration_ms": duration_ms,
        "summary": summarize(findings, duration_ms),
    }


def _severity(finding):
    value = str(finding.get("severity", "medium")).upper()
    return value if value in SEVERITIES else "LOW"


@transaction.atomic
def save_scan(*, user, organization, project, filename, code, outcome):
    """Store the scan and its findings in two queries (bulk insert for findings)."""
    scan = CodeScan.objects.create(
        user=user, organization=organization, project=project, filename=filename[:255],
        language=outcome["language"], duration_ms=int(outcome["duration_ms"]), original_code=code,
        patched_code=outcome["patch"]["patched_code"], status="SUCCESS", is_vulnerable=bool(outcome["findings"]),
    )
    reports = VulnerabilityReport.objects.bulk_create([
        VulnerabilityReport(
            scan=scan, organization=organization, cwe_id=str(f.get("cwe_id", "UNKNOWN"))[:20],
            vulnerability_type=str(f.get("type", "Security issue"))[:100], engine=str(f.get("engine", ""))[:20],
            detected_by=[str(e)[:20] for e in f.get("detected_by", [])][:8], rule_id=str(f.get("rule_id", ""))[:120], language=str(f.get("language", ""))[:20], severity=_severity(f),
            line_number=f.get("line_start") or 0, description=f.get("message", ""),
            recommendation=f.get("recommendation", ""), fix_snippet=(f.get("fix") or {}).get("after", ""),
        )
        for f in outcome["findings"]
    ])
    for finding, report in zip(outcome["findings"], reports):
        finding["saved_id"] = report.id  # lets the UI ask for an explanation of this finding
    if organization:
        transaction.on_commit(lambda: stats_cache.bump(organization.id))
    return scan
