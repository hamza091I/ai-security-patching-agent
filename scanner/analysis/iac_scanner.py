"""Dependency-free IaC and container security rules.

The engine is intentionally conservative: it reads configuration as text, never
executes user supplied files, and returns the same normalized finding contract as
our language scanners. Rules are explicit so teams can add taxonomy-backed checks
without scattering regular expressions through the orchestrator.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from scanner.contracts import normalize_finding


@dataclass(frozen=True)
class IaCRule:
    rule_id: str
    cwe_id: str
    severity: str
    message: str
    recommendation: str
    patterns: tuple[str, ...]
    extensions: tuple[str, ...] = ()


RULES = (
    IaCRule("docker-root-user", "CWE-250", "high", "Docker image runs as root.", "Create a non-root user and use an explicit USER instruction.", (r"(?im)^\s*USER\s+root\s*$",), ("dockerfile", "docker")),
    IaCRule("docker-privileged", "CWE-250", "critical", "Container is started with privileged access.", "Remove privileged mode and grant only the capabilities the workload needs.", (r"(?i)--privileged\b", r"(?im)^\s*privileged\s*:\s*true\s*$"), ("yml", "yaml", "docker-compose.yml")),
    IaCRule("docker-latest-tag", "CWE-829", "medium", "Image uses the mutable latest tag.", "Pin the image to a reviewed immutable version or digest.", (r"(?im)^\s*FROM\s+[^\s:]+\s*$", r"(?im)image\s*:\s*[^\s:@]+:latest\b"), ("dockerfile", "docker", "yml", "yaml")),
    IaCRule("docker-add-package-manager", "CWE-829", "medium", "Docker build installs packages without a pinned version.", "Pin package versions and verify the base image and package source.", (r"(?im)^\s*RUN\s+.*\b(apt-get|apk|pip|npm)\s+install\b(?!.*[=<>~][0-9])",), ("dockerfile", "docker")),
    IaCRule("docker-add-secret", "CWE-798", "critical", "A secret-like file is copied into the image.", "Use a runtime secret store and exclude credentials from the build context.", (r"(?im)^\s*COPY\s+.*\b(\.env|id_rsa|credentials|secret)\b",), ("dockerfile", "docker")),
    IaCRule("docker-curl-pipe-shell", "CWE-494", "high", "Build downloads and executes a script without verification.", "Verify a checksum or signature before executing downloaded content.", (r"(?i)\b(curl|wget)\b[^\n|]*\|\s*(sh|bash)\b",), ("dockerfile", "docker")),
    IaCRule("docker-host-network", "CWE-284", "high", "Container uses host networking.", "Use an isolated application network and expose only required ports.", (r"(?im)^\s*network_mode\s*:\s*host\s*$",), ("yml", "yaml", "docker-compose.yml")),
    IaCRule("docker-host-pid", "CWE-284", "high", "Container shares the host PID namespace.", "Remove host PID mode unless there is a documented, reviewed requirement.", (r"(?im)^\s*pid\s*:\s*host\s*$",), ("yml", "yaml", "docker-compose.yml")),
    IaCRule("docker-unbounded-capabilities", "CWE-250", "high", "Container adds all Linux capabilities.", "Drop all capabilities and add only the minimum required capability.", (r"(?i)cap_add\s*:\s*\[?\s*ALL\s*\]?",), ("yml", "yaml", "docker-compose.yml")),
    IaCRule("iac-public-cidr", "CWE-284", "high", "Infrastructure permits traffic from the public internet.", "Restrict ingress to known networks or security groups.", (r"0\.0\.0\.0/0", r"::/0"), ("tf", "hcl", "yml", "yaml", "json")),
    IaCRule("iac-public-bucket", "CWE-284", "high", "Object storage is configured for public access.", "Disable public access and grant scoped principals instead.", (r"(?i)\b(public_read|public_access|acl\s*[:=]\s*[\"']?public|block_public_acls\s*[:=]\s*false)",), ("tf", "hcl", "yml", "yaml", "json")),
    IaCRule("iac-encryption-disabled", "CWE-311", "high", "Storage encryption is disabled or omitted explicitly.", "Enable provider-managed or customer-managed encryption at rest.", (r"(?i)\b(encrypted|encryption)\s*[:=]\s*(false|disabled|none)\b",), ("tf", "hcl", "yml", "yaml", "json")),
    IaCRule("iac-logging-disabled", "CWE-778", "medium", "Audit or access logging is disabled.", "Enable audit logs and retain them in a protected destination.", (r"(?i)\b(logging|audit_logging|access_logs)\s*[:=]\s*(false|disabled|none)\b",), ("tf", "hcl", "yml", "yaml", "json")),
    IaCRule("iac-admin-wildcard", "CWE-269", "critical", "IAM policy grants administrative wildcard access.", "Replace wildcard actions/resources with the smallest required permission set.", (r"(?i)\"Action\"\s*:\s*\"\*\"", r"(?i)actions?\s*=\s*\[?\s*\"\*\"", r"(?i)role\s*[:=].*admin"), ("tf", "hcl", "json", "yml", "yaml")),
    IaCRule("iac-hardcoded-password", "CWE-798", "critical", "Infrastructure contains a hardcoded password or token.", "Reference a secret manager or environment-backed secret, not a literal.", (r"(?i)\b(password|token|secret|api_key)\s*[:=]\s*[\"'][^\"']{8,}[\"']",), ("tf", "hcl", "json", "yml", "yaml", "env")),
    IaCRule("k8s-privileged", "CWE-250", "critical", "Kubernetes container is privileged.", "Set privileged to false and use a restricted security context.", (r"(?im)^\s*privileged\s*:\s*true\s*$",), ("yml", "yaml")),
    IaCRule("k8s-root", "CWE-250", "high", "Kubernetes workload permits root execution.", "Set runAsNonRoot and a non-zero runAsUser.", (r"(?im)^\s*runAsNonRoot\s*:\s*false\s*$", r"(?im)^\s*runAsUser\s*:\s*0\s*$"), ("yml", "yaml")),
    IaCRule("k8s-hostpath", "CWE-732", "high", "Kubernetes mounts a hostPath volume.", "Use a managed PersistentVolume or a narrowly scoped projected volume.", (r"(?im)^\s*hostPath\s*:\s*$",), ("yml", "yaml")),
    IaCRule("k8s-host-network", "CWE-284", "high", "Kubernetes pod uses the host network namespace.", "Remove hostNetwork unless explicitly required and reviewed.", (r"(?im)^\s*hostNetwork\s*:\s*true\s*$",), ("yml", "yaml")),
    IaCRule("k8s-default-service-account", "CWE-269", "medium", "Workload relies on the default service account.", "Use a dedicated service account with least-privilege RBAC.", (r"(?im)^\s*serviceAccountName\s*:\s*default\s*$",), ("yml", "yaml")),
    IaCRule("k8s-unbounded-resource", "CWE-400", "medium", "Container has no resource limits.", "Set CPU and memory requests and limits for workload isolation.", (r"(?im)^\s*containers\s*:\s*$",), ("yml", "yaml")),
    IaCRule("k8s-nodeport", "CWE-284", "medium", "Kubernetes service is exposed through NodePort.", "Prefer an internal service or reviewed ingress with authentication.", (r"(?im)^\s*type\s*:\s*NodePort\s*$",), ("yml", "yaml")),
)


def _language(filename: str) -> str:
    name = filename.lower().replace("\\", "/").rsplit("/", 1)[-1]
    if name in {"dockerfile", "containerfile"} or name.startswith("dockerfile."):
        return "docker"
    if name.endswith((".tf", ".tfvars", ".hcl")):
        return "terraform"
    if name.endswith((".yml", ".yaml")):
        return "yaml"
    if name.endswith(".json"):
        return "json"
    if name.endswith(".env"):
        return "env"
    return "iac"


def scan_iac_docker(code: str, filename: str = "") -> list[dict]:
    language = _language(filename)
    basename = filename.lower().replace("\\", "/").rsplit("/", 1)[-1]
    findings: list[dict] = []
    for rule in RULES:
        if rule.extensions and not any(
            language == ext or basename == ext or basename.endswith(f".{ext}")
            for ext in rule.extensions
        ):
            continue
        for line_number, line in enumerate(code.splitlines(), 1):
            if any(re.search(pattern, line) for pattern in rule.patterns):
                findings.append(normalize_finding({
                    "cwe_id": rule.cwe_id,
                    "rule_id": rule.rule_id,
                    "type": "Infrastructure Misconfiguration",
                    "severity": rule.severity,
                    "line": line_number,
                    "line_start": line_number,
                    "line_end": line_number,
                    "message": rule.message,
                    "evidence": line.strip()[:500],
                    "recommendation": rule.recommendation,
                }, engine="iac", language=language))
                break
    return findings
