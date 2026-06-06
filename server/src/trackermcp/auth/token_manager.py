"""Token management helpers shared by runtime and CLI scripts."""

from __future__ import annotations

import hashlib
import secrets
from pathlib import Path

import yaml

from .models import TokenFile, TokenRecord


DEFAULT_SCOPES = [
    "tracker:issue:read",
    "tracker:comments:read",
    "tracker:links:read",
    "tracker:search:read",
]


class TokenManager:
    """Read, mutate and persist token configuration."""

    def __init__(self, path: Path) -> None:
        self._path = path

    def load_file(self) -> TokenFile:
        """Load token file from disk or return an empty config."""
        if not self._path.exists():
            return TokenFile(tokens=[])
        raw_data = yaml.safe_load(self._path.read_text(encoding="utf-8")) or {}
        return TokenFile.model_validate(raw_data)

    def save_file(self, token_file: TokenFile) -> None:
        """Persist token file to disk."""
        payload = token_file.model_dump(mode="json")
        self._path.write_text(
            yaml.safe_dump(payload, allow_unicode=True, sort_keys=False),
            encoding="utf-8",
        )

    def add_token(
        self,
        *,
        token_id: str,
        name: str,
        owner: str,
        scopes: list[str] | None = None,
        expires_at: str | None = None,
    ) -> tuple[str, TokenRecord]:
        """Add token record and return raw token with stored record."""
        token_file = self.load_file()
        existing_ids = {token_record.id for token_record in token_file.tokens}
        if token_id in existing_ids:
            raise ValueError(f"Token id already exists: {token_id}")

        raw_token = secrets.token_urlsafe(32)
        token_hash = f"sha256:{hashlib.sha256(raw_token.encode()).hexdigest()}"
        token_record = TokenRecord(
            id=token_id,
            name=name,
            owner=owner,
            token_hash=token_hash,
            scopes=scopes or DEFAULT_SCOPES,
            enabled=True,
            expires_at=expires_at,
        )
        token_file.tokens.append(token_record)
        self.save_file(token_file)
        return raw_token, token_record

    def remove_token(self, token_id: str) -> None:
        """Remove token record by id."""
        token_file = self.load_file()
        remaining_tokens = [
            token_record
            for token_record in token_file.tokens
            if token_record.id != token_id
        ]
        if len(remaining_tokens) == len(token_file.tokens):
            raise ValueError(f"Token id not found: {token_id}")
        token_file.tokens = remaining_tokens
        self.save_file(token_file)
