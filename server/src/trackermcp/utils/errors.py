"""Project-specific exceptions."""


class TrackerMCPError(Exception):
    """Base project error."""


class AuthenticationError(TrackerMCPError):
    """Raised when external token validation fails."""


class AuthorizationError(TrackerMCPError):
    """Raised when token scopes are insufficient."""


class TrackerAPIError(TrackerMCPError):
    """Base Tracker API error with status context."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        response_text: str | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.response_text = response_text


class TrackerUnauthorizedError(TrackerAPIError):
    """Raised when Tracker credentials are invalid."""


class TrackerForbiddenError(TrackerAPIError):
    """Raised when Tracker denies access."""


class TrackerNotFoundError(TrackerAPIError):
    """Raised when requested Tracker entity is missing."""


class TrackerRateLimitError(TrackerAPIError):
    """Raised when Tracker rate limit is hit."""


class TrackerTransportError(TrackerAPIError):
    """Raised on network or timeout failure."""
