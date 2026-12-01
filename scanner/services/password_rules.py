"""Extra password rule: mix at least three kinds of characters."""
import re

from django.core.exceptions import ValidationError

KINDS = [(r"[a-z]", "lowercase"), (r"[A-Z]", "uppercase"), (r"\d", "number"), (r"[^A-Za-z0-9]", "symbol")]


class MixedCharactersValidator:
    def validate(self, password, user=None):
        found = sum(1 for pattern, _ in KINDS if re.search(pattern, password or ""))
        if found < 3:
            raise ValidationError("Use at least three of: lowercase, uppercase, numbers, symbols.", code="password_too_simple")

    def get_help_text(self):
        return "Your password needs at least three of: lowercase, uppercase, numbers, symbols."
