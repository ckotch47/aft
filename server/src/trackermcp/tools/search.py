"""Search tools."""

from fastmcp import FastMCP

from ..tracker.service import TrackerService
from .context import require_scopes


def register_search_tools(server: FastMCP) -> None:
    """Register search-related MCP tools."""
    tracker_service = TrackerService()

    @server.tool(name="search_issues")
    async def search_issues(
        query: str,
        page: int = 1,
        per_page: int = 20,
    ) -> list[dict]:
        """Search issues in Yandex Tracker."""
        require_scopes("tracker:search:read")
        issues = await tracker_service.search_issues(
            query,
            page=page,
            per_page=per_page,
        )
        return [issue.model_dump() for issue in issues]
