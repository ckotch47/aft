"""Comment tools."""

from fastmcp import FastMCP

from ..tracker.service import TrackerService
from .context import require_scopes


def register_comment_tools(server: FastMCP) -> None:
    """Register comment-related MCP tools."""
    tracker_service = TrackerService()

    @server.tool(name="get_issue_comments")
    async def get_issue_comments(
        issue_key: str,
        page: int = 1,
        per_page: int = 50,
    ) -> list[dict]:
        """Fetch normalized issue comments from Yandex Tracker."""
        require_scopes("tracker:comments:read")
        comments = await tracker_service.get_issue_comments(
            issue_key,
            page=page,
            per_page=per_page,
        )
        return [comment.model_dump() for comment in comments]
