"""MCP auth middleware."""

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from .service import auth_service


class MCPAuthMiddleware(BaseHTTPMiddleware):
    """Verify bearer token and attach auth context to request state."""

    async def dispatch(self, request: Request, call_next):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return JSONResponse(
                {"error": "Missing or invalid Authorization header"},
                status_code=401,
            )

        raw_token = auth_header.replace("Bearer ", "", 1)

        try:
            token_record = auth_service.validate_token(raw_token)
        except Exception:
            return JSONResponse(
                {"error": "Invalid or expired API token"},
                status_code=401,
            )

        request.state.token_id = token_record.id
        request.state.token_name = token_record.name
        request.state.token_owner = token_record.owner
        request.state.token_scopes = token_record.scopes

        response = await call_next(request)
        content_type = response.headers.get("content-type", "")
        if (
            content_type.startswith("text/event-stream")
            and "charset=" not in content_type.lower()
        ):
            response.headers["content-type"] = "text/event-stream; charset=utf-8"
        return response
