"""Turn scan findings into a SARIF report and a pull-request comment."""

from scanner.services.provider_clients import normalize_ref

STATUS_CONTEXT = "ai-security-patching-agent/security"
SEVERITY_LEVELS = {"CRITICAL": "error", "HIGH": "error", "MEDIUM": "warning", "LOW": "note"}
SEVERITY_RANK = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}


def build_sarif(findings, tool_name="Tarmeem Security Scanner"):
    rules = {}
    results = []
    for finding in findings:
        rule_id = str(finding.get("rule_id") or finding.get("cwe_id") or "security-rule")
        cwe_id = str(finding.get("cwe_id") or "")
        rules.setdefault(rule_id, {
            "id": rule_id,
            "name": str(finding.get("type") or rule_id),
            "shortDescription": {"text": str(finding.get("type") or rule_id)},
            "helpUri": f"https://cwe.mitre.org/data/definitions/{cwe_id.split('-')[-1]}.html" if cwe_id.startswith("CWE-") else "",
            "properties": {"tags": [tag for tag in ("security", cwe_id) if tag]},
        })
        region = {"startLine": int(finding.get("line_start") or 1)}
        if finding.get("line_end"):
            region["endLine"] = int(finding["line_end"])
        results.append({
            "ruleId": rule_id,
            "level": SEVERITY_LEVELS.get(finding["severity"], "warning"),
            "message": {"text": str(finding.get("message") or "Security issue detected.")},
            "locations": [{
                "physicalLocation": {
                    "artifactLocation": {"uri": finding["file"]},
                    "region": region,
                }
            }],
            "properties": {
                "severity": finding["severity"],
                "confidence": finding.get("confidence"),
                "engine": finding.get("engine"),
                "cwe": cwe_id,
            },
        })
    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [{
            "tool": {
                "driver": {
                    "name": tool_name,
                    "informationUri": "https://github.com/hamza091I/ai-security-patching-agent",
                    "rules": list(rules.values()),
                }
            },
            "results": results,
        }],
    }


def build_comment(event, summary, findings, dashboard_url=""):
    icon = "✅" if summary["passed"] else "❌"
    verdict = "passed — no blocking findings" if summary["passed"] else "blocked — critical or high severity findings detected"
    if summary["failed_jobs"]:
        verdict = "incomplete — one or more files could not be scanned"
    lines = [
        f"## {icon} Tarmeem Security Scanner — {verdict}",
        "",
        f"**Event:** {event.event_type} · **Ref:** `{normalize_ref(event.ref) or 'unknown'}`"
        + (f" · **Commit:** `{event.commit_sha[:12]}`" if event.commit_sha else ""),
        f"**Files scanned:** {summary['files_scanned']} · **Findings:** {summary['total']}"
        f" · **Blocking:** {summary['blocking']}",
        "",
        "| Severity | Count |",
        "| --- | --- |",
    ]
    for severity in ("CRITICAL", "HIGH", "MEDIUM", "LOW"):
        lines.append(f"| {severity.title()} | {summary['severity_counts'].get(severity, 0)} |")
    if findings:
        lines += ["", "<details><summary>Top findings</summary>", "", "| File | Line | Rule | Severity |", "| --- | --- | --- | --- |"]
        for finding in findings[:10]:
            lines.append(
                f"| `{finding['file']}` | {finding['line_start']} | {finding.get('cwe_id') or finding.get('rule_id') or 'security'} | {finding['severity']} |"
            )
        if len(findings) > 10:
            lines.append(f"| … | | {len(findings) - 10} more finding(s) | |")
        lines += ["", "</details>"]
    if not summary["passed"]:
        lines += [
            "",
            f"The `{STATUS_CONTEXT}` commit status is failing. Add it as a required status check "
            "in branch protection to block merging until the findings are fixed.",
        ]
    if dashboard_url:
        lines += ["", f"[Open the Tarmeem dashboard]({dashboard_url})"]
    lines += ["", "_This comment is generated automatically. Patches are proposals that require human review._"]
    return "\n".join(lines)
