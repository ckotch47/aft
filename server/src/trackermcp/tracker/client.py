"""HTTP client for Yandex Tracker."""

import asyncio
from typing import Any

import httpx

from ..config import settings
from ..utils.errors import (
    TrackerAPIError,
    TrackerForbiddenError,
    TrackerNotFoundError,
    TrackerRateLimitError,
    TrackerTransportError,
    TrackerUnauthorizedError,
)
from ..utils.logging import get_logger

logger = get_logger(__name__)


class TrackerClient:
    """Thin async wrapper over Yandex Tracker HTTP API."""

    base_url = "https://api.tracker.yandex.net/v3"

    def __init__(self) -> None:
        self._headers = {
            "Authorization": f"OAuth {settings.yandex_tracker_access_token}",
            settings.yandex_tracker_org_header: settings.yandex_tracker_org_id,
        }
        self._timeout = settings.trackermcp_timeout_seconds
        self._retry_attempts = settings.trackermcp_retry_attempts
        self._retry_delay_seconds = settings.trackermcp_retry_delay_seconds
        self._client: httpx.AsyncClient | None = None

    async def start(self) -> None:
        """Initialize shared AsyncClient."""
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=self._timeout)

    async def stop(self) -> None:
        """Close shared AsyncClient."""
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    async def get_issue(self, issue_key: str) -> dict:
        """Fetch raw issue payload by key."""
        return await self._request(
            "GET",
            f"{self.base_url}/issues/{issue_key}",
        )

    async def get_issue_comments(
        self,
        issue_key: str,
        *,
        page: int = 1,
        per_page: int = 50,
    ) -> list[dict]:
        """Fetch raw issue comments."""
        return await self._request(
            "GET",
            f"{self.base_url}/issues/{issue_key}/comments",
            params={"page": page, "perPage": per_page},
        )

    async def get_issue_links(self, issue_key: str) -> list[dict]:
        """Fetch raw issue links."""
        return await self._request(
            "GET",
            f"{self.base_url}/issues/{issue_key}/links",
        )

    async def search_issues(
        self,
        query: str,
        *,
        page: int = 1,
        per_page: int = 20,
    ) -> list[dict]:
        """Search raw issues by query string."""
        return await self._request(
            "POST",
            f"{self.base_url}/issues/_search",
            params={"page": page, "perPage": per_page},
            json={"query": query},
        )

    async def _request(
        self,
        method: str,
        url: str,
        *,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> dict | list[dict]:
        """Execute Tracker request with retry and normalized errors."""
        if self._client is None:
            await self.start()
        assert self._client is not None
        last_error: Exception | None = None
        for attempt in range(1, self._retry_attempts + 2):
            try:
                response = await self._client.request(
                    method,
                    url,
                    headers=self._headers,
                    params=params,
                    json=json,
                )
                if response.status_code in {429, 500, 502, 503, 504} and attempt <= self._retry_attempts:
                    logger.warning(
                        "Tracker request retryable status %s on %s %s (attempt %s/%s)",
                        response.status_code,
                        method,
                        url,
                        attempt,
                        self._retry_attempts + 1,
                    )
                    await asyncio.sleep(self._retry_delay_seconds)
                    continue
                self._raise_for_status(response, method=method, url=url)
                return response.json()
            except httpx.TimeoutException as exc:
                last_error = exc
                logger.warning(
                    "Tracker request timeout on %s %s (attempt %s/%s)",
                    method,
                    url,
                    attempt,
                    self._retry_attempts + 1,
                )
                if attempt <= self._retry_attempts:
                    await asyncio.sleep(self._retry_delay_seconds)
                    continue
                raise TrackerTransportError("Tracker request timed out") from exc
            except httpx.HTTPError as exc:
                last_error = exc
                raise TrackerTransportError("Tracker transport error") from exc
        raise TrackerTransportError("Tracker request failed after retries") from last_error

    @staticmethod
    def _raise_for_status(
        response: httpx.Response,
        *,
        method: str,
        url: str,
    ) -> None:
        """Raise normalized Tracker API error by status code."""
        if response.is_success:
            return
        response_text = response.text
        status_code = response.status_code
        message = f"Tracker API error on {method} {url}: HTTP {status_code}"
        if status_code == 401:
            raise TrackerUnauthorizedError(
                message,
                status_code=status_code,
                response_text=response_text,
            )
        if status_code == 403:
            raise TrackerForbiddenError(
                message,
                status_code=status_code,
                response_text=response_text,
            )
        if status_code == 404:
            raise TrackerNotFoundError(
                message,
                status_code=status_code,
                response_text=response_text,
            )
        if status_code == 429:
            raise TrackerRateLimitError(
                message,
                status_code=status_code,
                response_text=response_text,
            )
        raise TrackerAPIError(
            message,
            status_code=status_code,
            response_text=response_text,
        )


tracker_client = TrackerClient()
