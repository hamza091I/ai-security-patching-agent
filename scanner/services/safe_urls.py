"""Stop SSRF: we only ever fetch repositories from the real GitHub/GitLab."""
from urllib.parse import urlparse

ALLOWED_HOSTS = {"github.com", "www.github.com", "gitlab.com", "www.gitlab.com"}


def check_repository_url(url):
    parsed = urlparse(url or "")
    if parsed.scheme != "https":
        return "Use an https:// repository link."
    if (parsed.hostname or "").lower() not in ALLOWED_HOSTS or parsed.port not in (None, 443):
        return "Only github.com and gitlab.com repositories are supported."
    if parsed.username or parsed.password:
        return "Don't put credentials in the link. Connect the account instead."
    if len([part for part in parsed.path.split("/") if part]) < 2:
        return "The link must include the owner and repository name."
    return None
