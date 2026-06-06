"""Link tools."""

from fastmcp import FastMCP

from ..tracker.service import TrackerService
from .context import require_scopes


def register_link_tools(server: FastMCP) -> None:
    """Register link-related MCP tools."""
    tracker_service = TrackerService()

    @server.tool(name="get_issue_links")
    async def get_issue_links(issue_key: str) -> list[dict]:
        """Fetch normalized issue links from Yandex Tracker."""
        require_scopes("tracker:links:read")
        links = await tracker_service.get_issue_links(issue_key)
        return [link.model_dump() for link in links]
