from datetime import date
from uuid import UUID

from app.core.logger import logger
from app.service.report_builder import ReportBuilder
from app.service.tenant_report_builder import TenantReportBuilder
from app.service.whatsapp_service import WhatsAppService


async def process_and_send_report(
    plant_id: UUID,
    to_number: str,
    report_date: date,
    tenant_id: UUID | None = None,
) -> None:
    logger.info(
        "Generating report: plant=%s tenant=%s date=%s to=%s",
        plant_id, tenant_id, report_date, to_number,
    )
    builder = ReportBuilder()
    report  = await builder.build_daily_report(
        plant_id=plant_id,
        report_date=report_date,
        generate_pdf=True,
        show_hierarchy=False,
    )
    whatsapp = WhatsAppService()

    if report.get("pdf_url"):
        whatsapp.send_report(
            to_number=to_number,
            message=(
                f"☀️ *Solar Report* — {report_date.strftime('%d-%m-%Y')}\n"
                "📄 Your PDF report is attached below."
            ),
            report_url=report["pdf_url"],
            pdf_path=report.get("pdf_path"),
        )
    else:
        whatsapp.send_report(to_number=to_number, message=report["message"])

    logger.info(
        "Report sent: plant=%s date=%s pdf=%s",
        plant_id, report_date, report.get("pdf_url"),
    )


async def process_and_send_tenant_report(
    tenant_id: UUID,
    to_number: str,
    report_date: date,
) -> None:
    """
    Build and send a tenant-level daily report via WhatsApp.
    - Generates a PDF with tenant stats + plant breakdown table
    - Sends PDF if available, otherwise falls back to text message
    """
    logger.info(
        "Generating tenant report: tenant=%s date=%s to=%s",
        tenant_id, report_date, to_number,
    )

    builder = TenantReportBuilder()
    report = await builder.build_daily_tenant_report(
        tenant_id=tenant_id,
        report_date=report_date,
        generate_pdf=True,
    )

    # Skip sending if no data
    if report.get("no_data"):
        logger.info(
            "No tenant data — skipping send: tenant=%s date=%s",
            tenant_id, report_date,
        )
        return

    whatsapp = WhatsAppService()

    if report.get("pdf_url"):
        whatsapp.send_report(
            to_number=to_number,
            message=(
                f"🏢 *Tenant Daily Report* — {report_date.strftime('%d-%m-%Y')}\n"
                "📄 Your PDF report is attached below."
            ),
            report_url=report["pdf_url"],
            pdf_path=report.get("pdf_path"),
        )
    else:
        whatsapp.send_report(to_number=to_number, message=report["message"])

    logger.info(
        "Tenant report sent: tenant=%s date=%s pdf=%s",
        tenant_id, report_date, report.get("pdf_url"),
    )

