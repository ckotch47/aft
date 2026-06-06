"""Runtime entrypoint for TrackerMCP."""

from __future__ import annotations

from contextlib import asynccontextmanager

import uvicorn
from fastmcp.utilities.lifespan import combine_lifespans
from fastapi import FastAPI

from .config import settings
from .server import get_mcp_http_app
from .tracker.client import tracker_client
from .utils.logging import configure_logging
from .utils.logging import get_logger

logger = get_logger(__name__)


@asynccontextmanager
async def tracker_client_lifespan(_: FastAPI):
    """Manage shared Tracker HTTP client lifecycle."""
    await tracker_client.start()
    try:
        yield
    finally:
        await tracker_client.stop()


def create_app() -> FastAPI:
    """Create outer FastAPI shell and mount MCP endpoint."""
    mcp_app = get_mcp_http_app()
    app = FastAPI(
        title="TrackerMCP",
        lifespan=combine_lifespans(mcp_app.lifespan, tracker_client_lifespan),
    )
    app.mount(settings.trackermcp_path, mcp_app)

    @app.get("/health")
    async def health() -> dict:
        """Basic process health endpoint."""
        return {"status": "ok", "service": "TrackerMCP"}

    return app


app = create_app()


def main() -> None:
    """Run TrackerMCP with standard uvicorn runtime."""
    configure_logging()
    logger.info(
        "Starting TrackerMCP on %s:%s%s",
        settings.trackermcp_host,
        settings.trackermcp_port,
        settings.trackermcp_path,
    )
    uvicorn.run(
        app,
        host=settings.trackermcp_host,
        port=settings.trackermcp_port,
        log_level=settings.trackermcp_log_level,
        access_log=True,
    )


if __name__ == "__main__":
    main()
