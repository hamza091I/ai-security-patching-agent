"""Check what someone wants to scan before we touch it."""
from pathlib import PurePosixPath

from scanner.analysis.orchestrator import detect_language

SUPPORTED_SUFFIXES = {".py", ".pyw", ".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx",
                      ".tf", ".tfvars", ".hcl", ".yml", ".yaml", ".json"}


def check_scan_input(code, filename, engine=None):
    """Return a friendly problem description, or None when the input is fine."""
    if not code or not code.strip():
        return "Paste some code to scan."
    if "\x00" in code:
        return "That looks like a binary file. Paste source code instead."
    name = PurePosixPath(filename or "").name
    if name != filename or name in {"", ".", ".."} or "\\" in filename:
        return "Use a plain file name like app.py, not a path."
    lower = name.lower()
    if not (lower.startswith("dockerfile") or lower == "containerfile" or PurePosixPath(lower).suffix in SUPPORTED_SUFFIXES):
        return "We scan Python, JavaScript, TypeScript, Dockerfiles, Terraform and YAML/JSON config."
    if engine and detect_language(code, name) != engine:
        return f"The file name doesn't match the language you picked ({engine})."
    return None
