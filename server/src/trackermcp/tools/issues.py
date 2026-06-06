"""Issue tools."""

from fastmcp import FastMCP

from ..tracker.service import TrackerService
from .context import require_scopes


def register_issue_tools(server: FastMCP) -> None:
    """Register issue-related MCP tools."""
    tracker_service = TrackerService()

    @server.tool(name="get_issue")
    async def get_issue(issue_key: str) -> dict:
        """Fetch normalized issue context from Yandex Tracker."""
        require_scopes("tracker:issue:read")
        issue = await tracker_service.get_issue(issue_key)
        return issue.model_dump()
