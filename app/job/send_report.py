import asyncio

from app.core.database import db_manager
from app.core.logger import logger
from app.service.scheudler import (
    send_daily_reports,
    send_tenant_daily_reports,
)


async def main():
    try:
        logger.info("Starting report job")

        # Initialize database connection
        await db_manager.initialize()

        # Send plant reports
        logger.info("Starting plant reports")
        await send_daily_reports()

        # Send tenant reports
        logger.info("Starting tenant reports")
        await send_tenant_daily_reports()

        logger.info("All reports completed successfully")

    except Exception:
        logger.exception("Report job failed")

    finally:
        # Close database connection
        await db_manager.close()
        logger.info("Database connection closed")


if __name__ == "__main__":
    asyncio.run(main())   