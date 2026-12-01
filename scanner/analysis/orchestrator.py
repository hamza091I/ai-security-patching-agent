"""Figure out which language a file is written in, from its name."""

_BY_EXTENSION = {
    ".py": "python", ".pyw": "python",
    ".js": "javascript", ".jsx": "javascript", ".mjs": "javascript", ".cjs": "javascript",
    ".ts": "typescript", ".tsx": "typescript",
    ".tf": "iac", ".tfvars": "iac", ".hcl": "iac", ".yml": "iac", ".yaml": "iac", ".json": "iac",
}
_IAC_NAMES = {"dockerfile", "containerfile", "docker-compose.yml", "docker-compose.yaml"}


def detect_language(code, filename=""):
    name = (filename or "").lower().rsplit("/", 1)[-1]
    if name in _IAC_NAMES or name.startswith("dockerfile"):
        return "iac"
    for extension, language in _BY_EXTENSION.items():
        if name.endswith(extension):
            return language
    return "python"
