import json
import os
from datetime import date
from uuid import UUID

from app.repositories.report_queries import ReportQueries
from app.utils.tenant_report_html import TenantHTMLReportGenerator
from app.utils.pdf_generator import PDFGenerator
from app.core.config import settings
from app.core.logger import logger


class TenantReportBuilder:

    def __init__(self):
        self.repo = ReportQueries()
        self.html_generator = TenantHTMLReportGenerator()

    async def build_daily_tenant_report(
        self,
        tenant_id: UUID,
        report_date: date,
        generate_pdf: bool = False,
    ) -> dict:
        """
        Build a tenant-level daily report:
        - Top section: tenant aggregate stats (from tenant_stats table)
        - Bottom section: plant-wise breakdown table with per-plant metrics
        """
        logger.info(f"Building tenant report tenant_id={tenant_id}, date={report_date}")

        # 1. Fetch tenant info
        tenant = await self.repo.get_tenant_info(tenant_id) or {}

        # 2. Fetch tenant aggregate stats
        tenant_stats = await self.repo.get_tenant_stats(tenant_id, report_date) or {}

        if not tenant_stats:
            logger.info(f"No tenant stats for tenant={tenant_id} date={report_date} — skipping")
            return {
                "tenant": tenant,
                "summary": {},
                "plant_rows": [],
                "message": (
                    f"No report data available for "
                    f"{tenant.get('name', 'tenant')} "
                    f"on {report_date.strftime('%d-%m-%Y')}"
                ),
                "pdf_url": None,
                "no_data": True,
            }

        # 3. Build tenant-level summary from tenant_stats
        summary = self._build_summary(
            tenant=tenant,
            stats=tenant_stats,
            report_date=report_date,
        )

        # 4. Fetch all plant stats under this tenant for the plant breakdown table
        all_plant_stats = await self.repo.get_all_plant_stats_for_tenant(
            tenant_id, report_date
        )

        # 5. Build plant-wise breakdown rows
        plant_rows = self._build_plant_rows(all_plant_stats)

        # 6. Build WhatsApp text message
        whatsapp_message = self._build_whatsapp_message(
            summary=summary,
            plant_rows=plant_rows,
            report_date=report_date,
        )

        response = {
            "tenant": tenant,
            "summary": summary,
            "plant_rows": plant_rows,
            "message": whatsapp_message,
            "pdf_url": None,
            "no_data": False,
        }

        # 7. Generate PDF if requested
        if generate_pdf:
            try:
                html_content = self.html_generator.generate_html(
                    tenant=tenant,
                    summary=summary,
                    plant_rows=plant_rows,
                    report_date=str(report_date),
                )

                base_url = settings.BASE_URL.rstrip("/")
                reports_dir = settings.REPORTS_DIR
                os.makedirs(reports_dir, exist_ok=True)

                tenant_name = tenant.get("name", "tenant").replace(" ", "_")
                pdf_gen = PDFGenerator()
                filename = PDFGenerator.generate_filename(
                    prefix=f"tenant_{str(tenant_name)[:12]}_{report_date}"
                )
                output_path = os.path.join(reports_dir, filename)
                pdf_gen.html_to_pdf(html_content, output_path)
                response["pdf_url"] = f"{base_url}/reports/{filename}"
                response["pdf_path"] = output_path

                logger.info(f"Tenant PDF generated: {response['pdf_url']}")

            except Exception:
                logger.exception("Tenant PDF generation failed, falling back to text")

        return response

    # ==========================================================
    # SUMMARY BUILDER
    # ==========================================================

    def _build_summary(self, tenant: dict, stats: dict, report_date: date) -> dict:
        """Build a summary dict from the tenant_stats row."""
        metrics = stats.get("stats") or {}
        if isinstance(metrics, str):
            try:
                metrics = json.loads(metrics)
            except (TypeError, ValueError):
                metrics = {}

        return {
            "tenant_name": tenant.get("name") or stats.get("tenant_name"),
            "date": str(stats.get("date") or report_date),

            # Generation
            "today_generation_kwh": float(metrics.get("today_generation_kwh") or 0),
            "total_generation_kwh": float(metrics.get("total_generation_kwh") or 0),
            "power_kw": float(metrics.get("power_kw") or 0),
            "energy_yield": float(metrics.get("energy_yield") or 0),
            "import_power_kw": float(metrics.get("import_power_kw") or 0),
            "today_import_kwh": float(metrics.get("today_import_kwh") or 0),
            "today_export_kwh": float(metrics.get("today_export_kwh") or 0),
            "total_export_kwh": float(metrics.get("total_export_kwh") or 0),
            "total_import_kwh": float(metrics.get("total_import_kwh") or 0),

            # Performance
            "pr": float(metrics.get("pr") or 0),
            "ac_pr": float(metrics.get("ac_pr") or 0),
            "dc_pr": float(metrics.get("dc_pr") or 0),
            "ac_cuf": float(metrics.get("ac_cuf") or 0),
            "dc_cuf": float(metrics.get("dc_cuf") or 0),

            # Health
            "active_alarm_count": int(metrics.get("active_alarm_count") or 0),
            "active_alert_count": int(metrics.get("active_alert_count") or 0),
            "resolved_alarm_count": int(metrics.get("resolved_alarm_count") or 0),
            "active_component_count": int(metrics.get("active_component_count") or 0),
            "inactive_component_count": int(metrics.get("inactive_component_count") or 0),
        }

    # ==========================================================
    # PLANT ROWS BUILDER (for plant-wise breakdown table)
    # ==========================================================

    def _build_plant_rows(self, all_plant_stats: list) -> list:
        """
        Build per-plant rows for the breakdown table.
        Each row: plant_name, generation, pr, cuf, ac_pr, dc_pr, yield,
                  active_alarms, inactive_components
        """
        plant_rows = []
        for ps in all_plant_stats:
            metrics = ps.get("stats") or {}
            if isinstance(metrics, str):
                try:
                    metrics = json.loads(metrics)
                except (TypeError, ValueError):
                    metrics = {}

            plant_rows.append({
                "plant_name": ps.get("plant_name", "Unknown"),
                "generation": float(metrics.get("today_generation_kwh") or 0),
                "pr": float(metrics.get("pr") or 0),
                "ac_cuf": float(metrics.get("ac_cuf") or 0),
                "dc_cuf":float(metrics.get("dc_cuf") or 0),
                "ac_pr": float(metrics.get("ac_pr") or 0),
                "dc_pr": float(metrics.get("dc_pr") or 0),
                "energy_yield": float(metrics.get("energy_yield") or 0),
                "active_alarms": int(metrics.get("active_alarm_count") or 0),
                "inactive_components": int(metrics.get("inactive_component_count") or 0),
                "dc_capacity_kw": float(ps.get("dc_capacity_kw") or 0),
                "ac_capacity_kw": float(ps.get("ac_capacity_kw") or 0),
                "has_data": bool(metrics),
            })
        return plant_rows

    # ==========================================================
    # WHATSAPP MESSAGE BUILDER
    # ==========================================================

    def _build_whatsapp_message(
        self,
        summary: dict,
        plant_rows: list,
        report_date: date,
    ) -> str:
        """Build WhatsApp text message for tenant daily report."""

        def g(key, default=0):
            return summary.get(key) or default

        tenant_name = summary.get("tenant_name") or "N/A"
        plant_count = len(plant_rows)

        lines = [
            f"🏢 *TENANT DAILY REPORT* | {report_date.strftime('%d-%m-%Y')}",
            "",
            f"🏢 {tenant_name}",
            f"🏭 {plant_count} Plants",
            "",
            "━" * 26,
            "⚡ *GENERATION*",
            f"  Today       : {g('today_generation_kwh'):>10,.1f} kWh",
            f"  Lifetime    : {g('total_generation_kwh'):>10,.1f} kWh",
            f"  Power       : {g('power_kw'):>10,.1f} kW",
            f"  Yield       : {g('energy_yield'):>10.2f} kWh/kW",
            "",
            "━" * 26,
            "📊 *PERFORMANCE*",
            f"  PR     : {g('pr'):>7.2f} %",
            f"  AC PR  : {g('ac_pr'):>7.2f} %",
            f"  DC PR  : {g('dc_pr'):>7.2f} %",
            f"  AC CUF : {g('ac_cuf'):>7.2f} %",
            f"  DC CUF : {g('dc_cuf'):>7.2f} %",
            "",
            "━" * 26,
            "🔋 *IMPORT / EXPORT*",
            f"  Import Power : {g('import_power_kw'):>10,.1f} kW",
            f"  Import Today : {g('today_import_kwh'):>10,.1f} kWh",
            f"  Export Today : {g('today_export_kwh'):>10,.1f} kWh",
            "",
            "━" * 26,
            "✅ *HEALTH*",
            f"  Active Alerts       : {int(g('active_alert_count'))}",
            f"  Active Alarms       : {int(g('active_alarm_count'))}",
            f"  Resolved Alarms     : {int(g('resolved_alarm_count'))}",
            f"  Active Components   : {int(g('active_component_count'))}",
            f"  Inactive Components : {int(g('inactive_component_count'))}",
            "",
            "━" * 26,
            "🏭 *PLANT BREAKDOWN*",
        ]

        for pr in plant_rows:
            lines.append(
                f"  {pr['plant_name']}: {pr['generation']:,.1f}kWh | "
                f"PR:{pr['pr']:.1f}% | CUF:{pr['ac_cuf']:.1f}%"
            )

        lines.extend([
            "",
            "━" * 26,
            "🌱 _Powered by IntelliSolar_",
        ])

        msg = "\n".join(lines)
        if len(msg) > 1580:
            msg = msg[:1577] + "..."
        return msg.strip()