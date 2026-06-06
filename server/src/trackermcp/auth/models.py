"""Auth models."""

from datetime import datetime
from typing import List

from pydantic import BaseModel, ConfigDict, Field


class TokenRecord(BaseModel):
    """Single API token record loaded from YAML."""

    model_config = ConfigDict(validate_assignment=True)

    id: str
    name: str
    owner: str
    token_hash: str
    scopes: list[str] = Field(default_factory=list)
    enabled: bool = True
    expires_at: datetime | None = None


class TokenFile(BaseModel):
    """Root YAML token file model."""

    model_config = ConfigDict(validate_assignment=True)

    tokens: List[TokenRecord] = Field(default_factory=list)
