"""System tools for local health checks."""

from fastmcp import FastMCP

from ..auth.service import auth_service


def register_system_tools(server: FastMCP) -> None:
    """Register system and health-check MCP tools."""

    @server.tool(name="ping")
    async def ping() -> dict:
        """Return local MCP server health without calling Tracker."""
        return {
            "status": "ok",
            "service": "TrackerMCP",
            "loaded_tokens": len(auth_service.get_loaded_tokens()),
        }
