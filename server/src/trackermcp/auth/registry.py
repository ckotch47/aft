"""In-memory token registry."""

from .models import TokenRecord


class TokenRegistry:
    """Hold token records in memory for fast runtime lookups."""

    def __init__(self, tokens: list[TokenRecord]) -> None:
        self._tokens_by_hash = {
            token_record.token_hash: token_record
            for token_record in tokens
        }

    def get_by_hash(self, token_hash: str) -> TokenRecord | None:
        """Return token record by token hash."""
        return self._tokens_by_hash.get(token_hash)

    def all_tokens(self) -> list[TokenRecord]:
        """Return all loaded token records."""
        return list(self._tokens_by_hash.values())

