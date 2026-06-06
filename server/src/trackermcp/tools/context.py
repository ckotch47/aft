"""Helpers for MCP request context."""

from fastmcp.server.dependencies import get_http_request

from ..utils.errors import AuthorizationError


def get_request_scopes() -> list[str]:
    """Return scopes attached by MCP auth middleware."""
    request = get_http_request()
    return list(getattr(request.state, "token_scopes", []))


def require_scopes(*required_scopes: str) -> None:
    """Raise if current request lacks required scopes."""
    granted_scopes = set(get_request_scopes())
    missing_scopes = [scope for scope in required_scopes if scope not in granted_scopes]
    if missing_scopes:
        raise AuthorizationError(
            f"Missing required scopes: {', '.join(missing_scopes)}"
        )
