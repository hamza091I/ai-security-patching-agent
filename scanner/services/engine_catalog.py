"""What each detection engine is, and how many rules it carries."""
from functools import lru_cache

from scanner.analysis import ast_parser, catalog_rules, iac_scanner, javascript_parser
from scanner.analysis.bandit_scanner import BANDIT_CWE

DESCRIPTIONS = {
    "ast": ("Python AST", "Walks the Python syntax tree to spot eval, pickle, shell calls, SQL string building and hardcoded secrets.", ["python"]),
    "bandit": ("Bandit", "Runs the open-source Bandit linter in a sandboxed subprocess and maps its checks to CWEs.", ["python"]),
    "javascript": ("JS/TS rules", "Parser-backed rules for JavaScript and TypeScript: XSS sinks, eval, child_process, SQL templates.", ["javascript", "typescript"]),
    "catalog": ("Catalog", "80 measurable patterns from our vulnerability catalog, each shipped with a vulnerable and secure example.", ["python", "javascript", "typescript"]),
    "iac": ("IaC & Docker", "Checks Dockerfiles, Compose, Kubernetes and Terraform for root users, privileged mode and open networks.", ["iac"]),
    "extended": ("Secrets & supply chain", "Finds hardcoded keys and tokens, unpinned downloads and risky container settings.", ["python", "javascript", "typescript", "iac"]),
}


@lru_cache(maxsize=1)
def rule_counts():
    """Static numbers: computed once per process."""
    return {
        "ast": len(ast_parser.RULES),
        "bandit": len(BANDIT_CWE),
        "javascript": len(javascript_parser.RULES),
        "catalog": len(catalog_rules.RULES),
        "iac": len(iac_scanner.RULES),
        "extended": 6,
    }


def engines():
    counts = rule_counts()
    return [{"id": key, "name": name, "description": text, "languages": langs, "rules": counts[key]}
            for key, (name, text, langs) in DESCRIPTIONS.items()]
