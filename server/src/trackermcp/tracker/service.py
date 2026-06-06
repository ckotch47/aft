"""Domain service over Tracker client."""

from .client import TrackerClient
from .client import tracker_client
from .models import (
    TrackerComment,
    TrackerIssue,
    TrackerIssueLink,
    TrackerIssueSearchResult,
    TrackerLinkedIssue,
    TrackerUser,
)
from ..utils.logging import get_logger

logger = get_logger(__name__)


class TrackerService:
    """Normalize Tracker data for MCP tools."""

    def __init__(self, client: TrackerClient | None = None) -> None:
        self._client = client or tracker_client

    async def get_issue(self, issue_key: str) -> TrackerIssue:
        """Return normalized issue by key."""
        raw_issue = await self._client.get_issue(issue_key)
        return TrackerIssue(
            key=raw_issue["key"],
            summary=raw_issue.get("summary", ""),
            description=raw_issue.get("description"),
            status=(raw_issue.get("status") or {}).get("display"),
        )

    async def get_issue_comments(
        self,
        issue_key: str,
        *,
        page: int = 1,
        per_page: int = 50,
    ) -> list[TrackerComment]:
        """Return normalized comments for issue."""
        raw_comments = await self._client.get_issue_comments(
            issue_key,
            page=page,
            per_page=per_page,
        )
        return [
            TrackerComment(
                id=str(raw_comment["id"]),
                text=raw_comment.get("text"),
                created_at=raw_comment.get("createdAt"),
                updated_at=raw_comment.get("updatedAt"),
                created_by=self._build_user(raw_comment.get("createdBy")),
            )
            for raw_comment in raw_comments
        ]

    async def get_issue_links(self, issue_key: str) -> list[TrackerIssueLink]:
        """Return normalized links for issue."""
        raw_links = await self._client.get_issue_links(issue_key)
        return [
            TrackerIssueLink(
                id=str(raw_link["id"]),
                direction=raw_link.get("direction"),
                relationship=(raw_link.get("type") or {}).get("id"),
                linked_issue=self._build_linked_issue(raw_link.get("object")),
                created_by=self._build_user(raw_link.get("createdBy")),
            )
            for raw_link in raw_links
        ]

    async def search_issues(
        self,
        query: str,
        *,
        page: int = 1,
        per_page: int = 20,
    ) -> list[TrackerIssueSearchResult]:
        """Return normalized issue search results."""
        raw_issues = await self._client.search_issues(
            query,
            page=page,
            per_page=per_page,
        )
        return [
            TrackerIssueSearchResult(
                key=raw_issue["key"],
                summary=raw_issue.get("summary", ""),
                status=(raw_issue.get("status") or {}).get("display"),
                assignee=self._build_user(raw_issue.get("assignee")),
            )
            for raw_issue in raw_issues
        ]

    @staticmethod
    def _build_user(raw_user: dict | None) -> TrackerUser | None:
        """Normalize Tracker user block."""
        if not raw_user:
            return None
        return TrackerUser(
            id=str(raw_user.get("id")) if raw_user.get("id") is not None else None,
            display=raw_user.get("display"),
        )

    def _build_linked_issue(self, raw_issue: dict | None) -> TrackerLinkedIssue | None:
        """Normalize linked issue block."""
        if not raw_issue:
            return None
        return TrackerLinkedIssue(
            key=raw_issue.get("key"),
            summary=raw_issue.get("summary"),
            status=(raw_issue.get("status") or {}).get("display"),
            assignee=self._build_user(raw_issue.get("assignee")),
        )
