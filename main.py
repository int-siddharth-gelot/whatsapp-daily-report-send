import os
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.core.database import db_manager
from app.core.logger import logger
from app.service.scheudler import start_scheduler

# ─── Lifespan ────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / shutdown hooks."""
    # Startup
    logger.info("Starting %s v%s", settings.APP_NAME, settings.APP_VERSION)
    await db_manager.initialize()
    start_scheduler()
    logger.info("Application ready")
    yield
    # Shutdown
    await db_manager.close()
    logger.info("Application shut down")

# ─── App ─────────────────────────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
)

# ─── Serve generated PDF reports as static files ─────────────
reports_dir = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "reports")
)
os.makedirs(reports_dir, exist_ok=True)
app.mount("/reports", StaticFiles(directory=reports_dir), name="reports")


# ─── Health check endpoint ───────────────────────────────────
@app.get("/health")
async def health():
    db_ok = await db_manager.health_check()
    return {
        "status": "ok" if db_ok else "degraded",
        "database": "connected" if db_ok else "disconnected",
    }


# ─── Entry point ─────────────────────────────────────────────
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8004,
        reload=True,
    )
