"""Repositories for auth configuration."""

from pathlib import Path

from .models import TokenRecord
from .token_manager import TokenManager


class YamlTokenRepository:
    """Load API tokens from a YAML file."""

    def __init__(self, path: Path) -> None:
        self._manager = TokenManager(path)

    def load_tokens(self) -> list[TokenRecord]:
        """Return all configured token records."""
        return self._manager.load_file().tokens
