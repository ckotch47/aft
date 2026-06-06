"""Authentication service."""

import hashlib
from datetime import datetime, timezone

from ..config import settings
from ..utils.errors import AuthenticationError
from .models import TokenRecord
from .repository import YamlTokenRepository
from .registry import TokenRegistry


class AuthService:
    """Validate external bearer tokens against in-memory token registry."""

    def __init__(self) -> None:
        self._repository = YamlTokenRepository(settings.trackermcp_tokens_file)
        self._registry = TokenRegistry(self._repository.load_tokens())

    def validate_token(self, raw_token: str) -> TokenRecord:
        """Validate raw token and return its token record."""
        hashed_token = f"sha256:{hashlib.sha256(raw_token.encode()).hexdigest()}"
        token_record = self._registry.get_by_hash(hashed_token)
        if token_record is None:
            raise AuthenticationError("Invalid token")
        if not token_record.enabled:
            raise AuthenticationError("Token disabled")
        if (
            token_record.expires_at is not None
            and token_record.expires_at < datetime.now(timezone.utc)
        ):
            raise AuthenticationError("Token expired")
        return token_record

    def get_loaded_tokens(self) -> list[TokenRecord]:
        """Return currently loaded token records."""
        return self._registry.all_tokens()


auth_service = AuthService()
