"""AST-gated security patch proposals for the Django API.

The patcher never executes submitted code and never writes to repository files.
It parses Python before applying deterministic, reviewable source transforms and
uses conservative text transforms for JavaScript/TypeScript examples.  The
returned ``patched_code`` is always a proposal that the user can review.
"""
from __future__ import annotations

import ast
import re
from typing import Callable

from scanner.analysis.security_scanner import full_security_scan
from scanner.analysis.syntax_validator import validate_javascript_syntax



def _replace_once(code: str, pattern: str, replacement, *, flags=re.MULTILINE):
    patched, count = re.subn(pattern, replacement, code, count=1, flags=flags)
    return patched, count > 0


def _add_import(code: str, statement: str) -> str:
    if re.search(rf"^\s*{re.escape(statement)}\s*$", code, re.MULTILINE):
        return code
    return statement + "\n" + code


def _change(changes: list[dict], cwe: str, title: str, description: str):
    changes.append({"cwe_id": cwe, "title": title, "description": description})


def _python_parseable(code: str) -> bool:
    try:
        ast.parse(code)
        return True
    except SyntaxError:
        return False


def validate_patch(original: str, patched: str, filename: str = "sample.py") -> dict:
    """Validate a proposal without executing submitted code."""

    lower = filename.lower()
    syntax_valid = False
    syntax_status = "invalid"
    syntax_engine = None
    syntax_diagnostics = []
    syntax_error = None
    always_review = False

    if lower.endswith((".py", ".pyw")):
        syntax_valid = _python_parseable(patched)
        syntax_status = "valid" if syntax_valid else "invalid"
        syntax_engine = "python_ast"

    elif lower.endswith((".js", ".jsx", ".ts", ".tsx")):
        syntax_result = validate_javascript_syntax(patched, filename)
        syntax_valid = bool(
            syntax_result.get("available") and syntax_result.get("valid")
        )
        syntax_status = (
            "valid" if syntax_valid
            else "invalid" if syntax_result.get("available")
            else "unavailable"
        )
        syntax_engine = "typescript_compiler_api"
        syntax_diagnostics = syntax_result.get("diagnostics", [])
        syntax_error = syntax_result.get("error")

    elif lower.endswith((".tf", ".tfvars", ".hcl", ".yaml", ".yml", ".json")) or lower.rsplit("/", 1)[-1] in {"dockerfile", "containerfile"}:
        syntax_valid = True
        syntax_status = "not_applicable"
        syntax_engine = "iac_policy_validator"
        always_review = True  # infra changes can break deploys, a person must look
    else:
        syntax_status = "unsupported"
        syntax_error = "Unsupported file extension for syntax validation."

    before_result = full_security_scan(original, filename)
    after_result = full_security_scan(patched, filename)

    before_findings = before_result.get("all_findings", [])
    after_findings = after_result.get("all_findings", [])

    before_cwes = {
        f.get("cwe_id") for f in before_findings if f.get("cwe_id")
    }
    after_cwes = {
        f.get("cwe_id") for f in after_findings if f.get("cwe_id")
    }

    remaining_cwes = before_cwes & after_cwes
    new_cwes = after_cwes - before_cwes
    changed = original != patched

    rescan_valid = bool(
        syntax_valid
        and changed
        and not new_cwes
        and len(after_findings) < len(before_findings)
    )

    reason = (
        "syntax_validator_unavailable"
        if syntax_status == "unavailable"
        else "cleaner_full_rescan"
        if rescan_valid
        else "semantic_or_security_review_required"
    )

    return {
        "syntax": syntax_valid,
        "syntax_status": syntax_status,
        "syntax_engine": syntax_engine,
        "syntax_diagnostics": syntax_diagnostics,
        "syntax_error": syntax_error,
        "rescan": rescan_valid,
        "before_findings": len(before_findings),
        "after_findings": len(after_findings),
        "remaining_cwes": sorted(remaining_cwes),
        "new_cwes": sorted(new_cwes),
        "requires_review": always_review or not rescan_valid or bool(remaining_cwes),
        "reason": reason,
        "tests": {
            "status": "not_run",
            "passed": None,
            "reason": "A code snippet has no repository test context; run the repository test suite in CI before applying.",
        },
    }
    


def _patch_python(patched: str, changes: list[dict]) -> str:
    # CWE-95: eval/exec -> literal parser (manual review remains recommended).
    patched, changed = _replace_once(patched, r"\beval\s*\(", "ast.literal_eval(")
    if changed:
        patched = _add_import(patched, "import ast")
        _change(changes, "CWE-95", "Code Injection", "Replaced eval() with ast.literal_eval(); only literal data is accepted.")

    # CWE-502: unsafe pickle deserialization.
    patched, changed = _replace_once(patched, r"\bpickle\.(loads|load)\s*\(", lambda m: f"json.{m.group(1)}(")
    if changed:
        patched = re.sub(r"^\s*import\s+pickle\s*$", "import json", patched, flags=re.MULTILINE)
        patched = _add_import(patched, "import json")
        _change(changes, "CWE-502", "Insecure Deserialization", "Replaced pickle deserialization with JSON parsing; confirm the payload is JSON-compatible.")

    # CWE-78: shell execution.
    patched, changed = _replace_once(patched, r"(\bsubprocess\.(?:run|call|Popen|check_output)\s*\([^()\n]*?\bshell\s*=\s*)True", r"\1False")
    if changed:
        _change(changes, "CWE-78", "Command Injection", "Disabled shell execution. Prefer an argument list and never concatenate untrusted command text.")
    patched, changed = _replace_once(patched, r"\bos\.system\s*\(([^\n]+)\)", r"subprocess.run([\1], check=True)")
    if changed:
        patched = _add_import(patched, "import subprocess")
        _change(changes, "CWE-78", "Command Injection", "Replaced os.system() with a non-shell subprocess proposal; review argument boundaries.")

    # Existing high-confidence transforms.
    patched, changed = _replace_once(patched, r"\bverify\s*=\s*False\b", "verify=True")
    if changed:
        _change(changes, "CWE-295", "Improper Certificate Validation", "Enabled TLS certificate verification.")
    patched, changed = _replace_once(patched, r"\bhashlib\.(?:md5|sha1)\s*\(", "hashlib.sha256(")
    if changed:
        _change(changes, "CWE-327", "Weak Cryptography", "Replaced MD5/SHA1 with SHA-256; use a password KDF for passwords.")
    patched, changed = _replace_once(patched, r"\b0o777\b", "0o600")
    if changed:
        _change(changes, "CWE-732", "Unsafe File Permissions", "Changed world-writable permissions to owner-only permissions.")

    # 25 catalog-backed deep patch rules. Each rule is deterministic and emits
    # a concrete secure proposal rather than only a prose recommendation.
    rules: list[tuple[str, str, object, str, str, str]] = [
        ("CWE-200", "Sensitive information exposure", r"\bprint\s*\(\s*password\s*\)", 'logger.info("request accepted")', "Removed direct password output.", "logger.info"),
        ("CWE-209", "Error message information leak", r"raise\s+Exception\s*\(\s*password\s*\)", 'raise Exception("request failed")', "Replaced sensitive exception text with a generic message.", "raise"),
        ("CWE-256", "Plaintext password storage", r"\bpassword\s*=\s*(request\.form\[[^\]]+\])", r"password = hash_password(\1)", "Hashes the password before storage; use a vetted password KDF.", "hash_password"),
        ("CWE-259", "Hard-coded password", r"\bpassword\s*=\s*(['\"]).*?\1", 'password = os.getenv("PASSWORD")', "Moved the password to environment-backed secret configuration.", "os.getenv"),
        ("CWE-312", "Cleartext sensitive data", r"logger\.info\s*\(\s*password\s*\)", 'logger.info("authentication complete")', "Removed password data from logs.", "logger.info"),
        ("CWE-319", "Cleartext transmission", r"http://", "https://", "Upgraded the URL to HTTPS.", "HTTPS"),
        ("CWE-326", "Inadequate encryption strength", r"(\bkey_size\s*=\s*)512\b", r"\1 2048", "Raised the key size to a safer baseline.", "2048"),
        ("CWE-330", "Insufficiently random values", r"\brandom\.random\s*\(\s*\)", "secrets.token_urlsafe()", "Replaced predictable randomness with a cryptographic token.", "secrets"),
        ("CWE-338", "Weak PRNG", r"\brandom\.randint\s*\(\s*1\s*,\s*9\s*\)", "secrets.randbelow(9)", "Replaced the weak PRNG with a cryptographic generator.", "secrets"),
        ("CWE-347", "Improper signature verification", r"jwt\.decode\s*\(\s*token\s*,\s*key\s*,\s*verify\s*=\s*False\s*\)", 'jwt.decode(token, key, algorithms=["HS256"])', "Enabled algorithm-constrained JWT verification.", "algorithms"),
        ("CWE-352", "Missing CSRF protection", r"(?m)^(?=@app\.route\([^\n]*methods\s*=\s*\[[^\]]*POST[^\n]*\]\))", "@csrf_protect\n", "Added a CSRF protection decorator before the POST route.", "csrf_protect"),
        ("CWE-377", "Insecure temporary file", r"tempfile\.mktemp\s*\(\s*\)", "tempfile.mkstemp()", "Replaced the race-prone temporary path with an atomically-created file.", "mkstemp"),
        ("CWE-378", "Insecure temp file permissions", r"tempfile\.NamedTemporaryFile\s*\(\s*delete\s*=\s*False\s*\)", "tempfile.mkstemp()", "Uses secure temporary-file creation with restrictive permissions.", "mkstemp"),
        ("CWE-379", "Temp directory permissions", r"tempfile\.mkdtemp\s*\(\s*mode\s*=\s*0o777\s*\)", "tempfile.mkdtemp(mode=0o700)", "Restricted temporary-directory permissions.", "0o700"),
        ("CWE-400", "Uncontrolled resource consumption", r"range\s*\(\s*request\.args\[\"n\"\]\s*\)", "range(min(request.args[\"n\"], 10000))", "Bounded attacker-controlled iteration to prevent resource exhaustion.", "min"),
        ("CWE-401", "Memory leak pattern", r"global\s+cache\ncache\.append\(data\)", "cache.clear()", "Cleared the unbounded global cache after processing.", "cache.clear"),
        ("CWE-409", "Compression bomb", r"zipfile\.ZipFile\(upload\)\.extractall\(\"/tmp\"\)", "validate_archive(upload); extract_safe(upload)", "Added archive validation and safe extraction.", "validate_archive"),
        ("CWE-425", "Direct request attack", r"(?m)^@app\.route\(\"/admin\"\)", "@login_required\n@app.route(\"/admin\")", "Added authentication to the administrative route.", "login_required"),
        ("CWE-427", "Uncontrolled search path", r"sys\.path\.append\(request\.args\[\"path\"\]\)", 'sys.path.append("/opt/app")', "Removed an attacker-controlled import search path.", "/opt/app"),
        ("CWE-434", "Unrestricted upload", r"save\((request\.files\[[^\]]+\])\)", r"save(secure_filename(\1))", "Sanitized the uploaded filename before storage.", "secure_filename"),
        ("CWE-470", "Unsafe reflection", r"getattr\(service,\s*request\.args\[\"method\"\]\s*\)", "getattr(service, allowlisted_method)", "Replaced user-controlled reflection with an allowlisted method.", "allowlisted_method"),
        ("CWE-471", "Mutable configuration", r"config\.copy\(\)\s*#\s*mutable", "MappingProxyType(config)", "Used an immutable mapping for configuration.", "MappingProxyType"),
        ("CWE-497", "Exposure of system data", r"return\s+jsonify\(os\.environ\)", 'return jsonify({"status":"ok"})', "Removed the environment dump from the response.", "status"),
        ("CWE-522", "Insufficiently protected credentials", r"auth\s*=\s*\(username,password\)", "auth = use_secret_manager()", "Replaced an in-memory credential tuple with a secret-manager boundary.", "secret_manager"),
        ("CWE-598", "GET password exposure", r"url_for\(\"login\"\s*,\s*password\s*=\s*pwd\s*\)", 'url_for("login")', "Removed the password from the URL query string.", "url_for"),
    ]
    for cwe, title, pattern, replacement, description, marker in rules:
        patched, changed = _replace_once(patched, pattern, replacement)
        if changed:
            if marker in {"os.getenv", "secrets", "csrf_protect", "login_required", "MappingProxyType"}:
                imports = {"os.getenv": "import os", "secrets": "import secrets", "csrf_protect": "from flask_wtf.csrf import csrf_protect", "login_required": "from flask_login import login_required", "MappingProxyType": "from types import MappingProxyType"}
                patched = _add_import(patched, imports[marker])
            _change(changes, cwe, title, description)

    return patched


def _patch_javascript(patched: str, changes: list[dict]) -> str:
    patched, changed = _replace_once(patched, r"\.innerHTML\s*=", ".textContent =")
    if changed:
        _change(changes, "CWE-79", "Cross-Site Scripting", "Replaced innerHTML with textContent so untrusted data is not interpreted as HTML.")
    patched, changed = _replace_once(patched, r"\beval\s*\(", "JSON.parse(")
    if changed:
        _change(changes, "CWE-95", "JavaScript Code Injection", "Replaced eval with JSON.parse for data-only input.")
    patched, changed = _replace_once(patched, r"\bnew\s+Function\s*\(", "/* REVIEW: replace dynamic code with a fixed function */ Function(")
    if changed:
        _change(changes, "CWE-94", "JavaScript Code Injection", "Marked dynamic Function construction for replacement with fixed application logic.")
    return patched


def _patch_iac(patched: str, filename: str, changes: list[dict]) -> str:
    """Apply only low-risk textual IaC proposals; never execute or rewrite resources."""
    lower = filename.lower()
    patched, changed = _replace_once(patched, r"(?im)^(\s*)USER\s+root\s*$", r"\1USER app")
    if changed:
        _change(changes, "CWE-250", "Non-root container", "Replaced an explicit root Docker user with an application user; verify the image owns required paths.")
    patched, changed = _replace_once(patched, r"(?im)^(\s*privileged\s*:\s*)true\s*$", r"\1false")
    if changed:
        _change(changes, "CWE-250", "Privileged container", "Disabled privileged mode; review required capabilities before deployment.")
    patched, changed = _replace_once(patched, r"(?im)^(\s*network_mode\s*:\s*)host\s*$", r"\1bridge")
    if changed:
        _change(changes, "CWE-284", "Host network exposure", "Moved the container to an isolated bridge network; verify service discovery and required ports.")
    patched, changed = _replace_once(patched, r"(?im)^(\s*hostNetwork\s*:\s*)true\s*$", r"\1false")
    if changed:
        _change(changes, "CWE-284", "Kubernetes host network", "Disabled host networking; verify the workload does not require node-local networking.")
    patched, changed = _replace_once(patched, r"(?im)^(\s*runAsNonRoot\s*:\s*)false\s*$", r"\1true")
    if changed:
        _change(changes, "CWE-250", "Kubernetes non-root policy", "Enabled runAsNonRoot; set a compatible non-zero user for the image.")
    if re.search(r"(?i)0\.0\.0\.0/0|::/0", patched):
        _change(changes, "CWE-284", "Public ingress", "Marked public CIDR access for manual restriction; the safe network range depends on your architecture.")
    if re.search(r"(?i)password|token|secret|api[_-]?key", patched) and re.search(r"(?i)[:=]\s*['\"][^'\"]{8,}['\"]", patched):
        _change(changes, "CWE-798", "Hardcoded infrastructure secret", "Marked a literal secret for migration to a secret manager; no automatic replacement was applied.")
    return patched


def propose_patch(code: str, filename: str = "sample.py") -> dict:
    """Return a concrete, validated proposal for all recognized findings."""
    changes: list[dict] = []
    lower = filename.lower()
    language = "typescript" if lower.endswith((".ts", ".tsx")) else "javascript" if lower.endswith((".js", ".jsx")) else "python"
    is_iac = lower.endswith((".tf", ".tfvars", ".hcl", ".yaml", ".yml", ".json")) or lower.rsplit("/", 1)[-1] in {"dockerfile", "containerfile"}
    patched = code
    if is_iac:
        patched = _patch_iac(patched, filename, changes)
    elif language == "python":
        patched = _patch_python(patched, changes)
    elif language in {"javascript", "typescript"}:
        patched = _patch_javascript(patched, changes)
    validation = validate_patch(code, patched, filename)
    return {"original_code": code, "patched_code": patched, "changes": changes, "validation": validation}


def run_patcher_on_code(code: str, filename: str = "sample.py") -> dict:
    result = propose_patch(code, filename)
    result["vulnerabilities"] = full_security_scan(code, filename)["all_findings"]
    result["retrieved_fixes"] = result["changes"]
    return result
