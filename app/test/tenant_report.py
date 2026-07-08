from datetime import date
from uuid import UUID

from app.handler.whatsapp_report_send import process_and_send_tenant_report
from app.core.database import db_manager

async def test_tenant_report():
    """
    Manual testing script for tenant reports.
    Run this file directly without using scheduler or daily_reports column.
    """
    try:
      
        await db_manager.initialize()

        await process_and_send_tenant_report(
            tenant_id=UUID("019eabc2-0203-72b9-81a6-1d69247d1f2b"),
            to_number="919316909811",
            report_date=date(2026, 7, 7),
        )
    
    finally:
        # Close database connection
        await db_manager.close()




if __name__ == "__main__":
    import asyncio
    asyncio.run(test_tenant_report())
