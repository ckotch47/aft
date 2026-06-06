"""Configuration models for TrackerMCP."""

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Environment-driven settings."""

    yandex_tracker_client_id: str = Field(alias="YANDEX_TRACKER_CLIENT_ID")
    yandex_tracker_client_secret: str = Field(alias="YANDEX_TRACKER_CLIENT_SECRET")
    yandex_tracker_access_token: str = Field(alias="YANDEX_TRACKER_ACCESS_TOKEN")
    yandex_tracker_refresh_token: str | None = Field(
        default=None,
        alias="YANDEX_TRACKER_REFRESH_TOKEN",
    )
    yandex_tracker_org_id: str = Field(alias="YANDEX_TRACKER_ORG_ID")
    yandex_tracker_org_header: str = Field(
        default="X-Cloud-Org-ID",
        alias="YANDEX_TRACKER_ORG_HEADER",
    )
    trackermcp_tokens_file: Path = Field(alias="TRACKERMCP_TOKENS_FILE")
    trackermcp_timeout_seconds: float = Field(
        default=20.0,
        alias="TRACKERMCP_TIMEOUT_SECONDS",
    )
    trackermcp_retry_attempts: int = Field(
        default=2,
        alias="TRACKERMCP_RETRY_ATTEMPTS",
    )
    trackermcp_retry_delay_seconds: float = Field(
        default=0.5,
        alias="TRACKERMCP_RETRY_DELAY_SECONDS",
    )
    trackermcp_host: str = Field(
        default="127.0.0.1",
        alias="TRACKERMCP_HOST",
    )
    trackermcp_port: int = Field(
        default=8123,
        alias="TRACKERMCP_PORT",
    )
    trackermcp_path: str = Field(
        default="/v1",
        alias="TRACKERMCP_PATH",
    )
    trackermcp_log_level: str = Field(
        default="info",
        alias="TRACKERMCP_LOG_LEVEL",
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
