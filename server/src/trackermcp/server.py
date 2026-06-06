"""FastMCP server assembly."""

from fastmcp import FastMCP

from .auth.middleware import MCPAuthMiddleware
from .tools.comments import register_comment_tools
from .tools.issues import register_issue_tools
from .tools.links import register_link_tools
from .tools.search import register_search_tools
from .tools.system import register_system_tools


def create_server() -> FastMCP:
    """Create and configure the FastMCP server."""
    server = FastMCP(name="TrackerMCP")
    register_system_tools(server)
    register_issue_tools(server)
    register_comment_tools(server)
    register_link_tools(server)
    register_search_tools(server)
    return server


def get_mcp_http_app():
    """Return Starlette MCP app with auth middleware."""
    mcp_app = create_server().http_app(path="/mcp")
    mcp_app.add_middleware(MCPAuthMiddleware)
    return mcp_app
