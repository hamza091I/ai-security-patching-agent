"""A secure replacement pattern for every CWE the scanner can report.

Most patterns come straight from the detection catalog (each catalog rule ships
a vulnerable and a secure example). The ones below fill the CWEs that are
detected by the AST, Bandit, IaC or secret engines instead of the catalog.
"""
from scanner.analysis.catalog_rules import _DATA as CATALOG

# cwe -> {language: (secure snippet, one-line why)}
HAND_WRITTEN = {
    "CWE-22": {"python": ('safe = (BASE_DIR / name).resolve()\nif not safe.is_relative_to(BASE_DIR):\n    raise PermissionError("path escapes upload folder")', "Resolve the path and refuse anything outside the allowed folder."),
               "javascript": ('const safe = path.resolve(BASE_DIR, name);\nif (!safe.startsWith(BASE_DIR + path.sep)) throw new Error("bad path");', "Resolve the path and refuse anything outside the allowed folder.")},
    "CWE-78": {"python": ('subprocess.run(["ping", "-c", "1", host], check=True, shell=False, timeout=10)', "Pass arguments as a list so the shell never interprets user input."),
               "javascript": ('execFile("ping", ["-c", "1", host], { timeout: 10_000 });', "execFile with an argument array never starts a shell.")},
    "CWE-95": {"python": ("value = ast.literal_eval(user_input)", "literal_eval only accepts data (numbers, strings, lists), never code."),
               "javascript": ("const value = JSON.parse(userInput);", "JSON.parse reads data and can't run code.")},
    "CWE-215": {"python": ("DEBUG = os.getenv(\"DJANGO_DEBUG\", \"0\") == \"1\"", "Debug pages leak internals; keep them off unless explicitly enabled.")},
    "CWE-250": {"iac": ("RUN useradd --system app\nUSER app", "Run the container as an unprivileged user.")},
    "CWE-276": {"python": ("os.umask(0o077)\nfd = os.open(path, os.O_CREAT | os.O_WRONLY, 0o600)", "Create files readable only by their owner."),
                "iac": ("RUN chmod 0750 /app && chown -R app:app /app", "Give the app user only the permissions it needs.")},
    "CWE-295": {"python": ('requests.get(url, timeout=10)  # verify=True is the default', "Keep certificate checks on so nobody can impersonate the server."),
                "javascript": ("https.get(url, { rejectUnauthorized: true });", "Keep certificate checks on so nobody can impersonate the server.")},
    "CWE-311": {"python": ("token = Fernet(KEY).encrypt(secret.encode())", "Encrypt sensitive values before storing them.")},
    "CWE-321": {"python": ('key = os.environ["ENCRYPTION_KEY"]', "Load keys from a secret store, never from source code."),
                "javascript": ("const key = process.env.ENCRYPTION_KEY;", "Load keys from a secret store, never from source code.")},
    "CWE-327": {"python": ("digest = hashlib.sha256(data).hexdigest()\n# passwords: argon2.PasswordHasher().hash(pw)", "MD5/SHA1 are broken; use SHA-256, and Argon2 for passwords."),
                "javascript": ('crypto.createHash("sha256").update(data).digest("hex");', "MD5/SHA1 are broken; use SHA-256.")},
    "CWE-362": {"python": ("with transaction.atomic():\n    row = Account.objects.select_for_update().get(pk=pk)", "Lock the row so two requests can't change it at the same time.")},
    "CWE-489": {"python": ("app.run(debug=False)", "Never ship with the debugger on: it allows remote code execution."),
                "javascript": ('if (process.env.NODE_ENV !== "production") app.use(devTools);', "Load debug tooling only outside production.")},
    "CWE-502": {"python": ("data = json.loads(payload)", "pickle can run code while loading; JSON can't."),
                "javascript": ("const data = JSON.parse(payload);", "Avoid serializers that rebuild arbitrary objects.")},
    "CWE-521": {"python": ("validate_password(password, user)  # length + common + mixed checks", "Enforce length and complexity on the server.")},
    "CWE-532": {"python": ('logger.info("login ok", extra={"user_id": user.id})', "Log ids, never passwords or tokens.")},
    "CWE-1275": {"python": ('response.set_cookie("sid", sid, samesite="Lax", secure=True, httponly=True)', "SameSite stops the cookie riding along on cross-site requests.")},
    "CWE-1426": {"python": ('CORS_ALLOWED_ORIGINS = ["https://app.example.com"]', "Allow exact origins instead of `*`."),
                 "javascript": ('cors({ origin: ["https://app.example.com"], credentials: true })', "Allow exact origins instead of `*`.")},
    "CWE-1429": {"python": ('if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):\n    next_url = "/"', "Only redirect to your own site.")},
    "CWE-1446": {"javascript": ("// keep tokens in an httpOnly cookie set by the server\nsessionStorage.removeItem('token');", "localStorage is readable by any script on the page.")},
    "CWE-1447": {"javascript": ("element.textContent = userText;  // or DOMPurify.sanitize(html)", "Render user text as text, not markup.")},
    "CWE-1448": {"javascript": ('spawn("node", ["worker.js"], { env: { PATH: process.env.PATH }, shell: false });', "Start child processes without a shell and with a minimal env.")},
    "CWE-798": {"python": ('API_KEY = os.environ["API_KEY"]', "Secrets belong in env vars or a vault, not in git."),
                "javascript": ("const apiKey = process.env.API_KEY;", "Secrets belong in env vars or a vault, not in git."),
                "iac": ("password: ${{ secrets.DB_PASSWORD }}", "Reference a secret manager instead of a literal.")},
    "CWE-284": {"iac": ('cidr_blocks = ["10.0.0.0/16"]\nnetwork_mode: bridge', "Keep resources on private networks with least privilege.")},
    "CWE-494": {"iac": ("RUN curl -fsSLo tool.tgz $URL && echo \"$SHA256  tool.tgz\" | sha256sum -c -", "Pin versions and check a checksum before running downloads.")},
}

LANGUAGE_FAMILY = {"python": "python", "javascript": "javascript", "typescript": "javascript", "iac": "iac"}


def _from_catalog():
    library = {}
    for cwe, title, language, _pattern, vulnerable, secure in CATALOG:
        library.setdefault(cwe, {}).setdefault(language, (secure, f"Safer pattern for {title.lower()}.", vulnerable))
    return library


_CATALOG_FIXES = _from_catalog()


def secure_pattern(cwe_id, language):
    """Return (snippet, why, example_of_bad) for a CWE, best language match first."""
    family = LANGUAGE_FAMILY.get(language, "python")
    for source in (HAND_WRITTEN.get(cwe_id, {}), _CATALOG_FIXES.get(cwe_id, {})):
        if family in source:
            snippet, why, *bad = source[family]
            return snippet, why, (bad[0] if bad else "")
    for source in (HAND_WRITTEN.get(cwe_id, {}), _CATALOG_FIXES.get(cwe_id, {})):
        if source:
            snippet, why, *bad = next(iter(source.values()))
            return snippet, why, (bad[0] if bad else "")
    return None
