"""Syntax validation for Python, JavaScript, and TypeScript code."""
import json
import subprocess
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
TYPESCRIPT_VALIDATOR = PROJECT_ROOT / "scanner" / "tools" / "validate_syntax.cjs"


def validate_javascript_syntax(code: str, filename: str) -> dict:
    """Validate JS/TS syntax without executing the submitted code."""
    try:
        result = subprocess.run(
            ["node", str(TYPESCRIPT_VALIDATOR), filename],
            input=code,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )

        data = json.loads(result.stdout)

        if not data.get("available"):
            return {
                "available": False,
                "valid": False,
                "diagnostics": [],
                "error": data.get("error", "TypeScript parser is unavailable."),
            }

        return data

    except FileNotFoundError:
        error = "Node.js is not installed or is not available in PATH."
    except subprocess.TimeoutExpired:
        error = "Syntax validation timed out."
    except (json.JSONDecodeError, OSError) as exc:
        error = f"Syntax validator failed: {exc}"

    return {
        "available": False,
        "valid": False,
        "diagnostics": [],
        "error": error,
    }
