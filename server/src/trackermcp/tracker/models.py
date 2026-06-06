"""Normalized models returned by Tracker services."""

from pydantic import BaseModel


class TrackerUser(BaseModel):
    """Minimal normalized Tracker user."""

    id: str | None = None
    display: str | None = None


class TrackerIssue(BaseModel):
    """Minimal normalized issue model."""

    key: str
    summary: str
    description: str | None = None
    status: str | None = None


class TrackerComment(BaseModel):
    """Normalized issue comment."""

    id: str
    text: str | None = None
    created_at: str | None = None
    updated_at: str | None = None
    created_by: TrackerUser | None = None


class TrackerLinkedIssue(BaseModel):
    """Minimal linked issue representation."""

    key: str | None = None
    summary: str | None = None
    status: str | None = None
    assignee: TrackerUser | None = None


class TrackerIssueLink(BaseModel):
    """Normalized issue link."""

    id: str
    direction: str | None = None
    relationship: str | None = None
    linked_issue: TrackerLinkedIssue | None = None
    created_by: TrackerUser | None = None


class TrackerIssueSearchResult(BaseModel):
    """Normalized issue search result."""

    key: str
    summary: str
    status: str | None = None
    assignee: TrackerUser | None = None
