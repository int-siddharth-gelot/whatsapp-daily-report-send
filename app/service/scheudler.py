import json
from datetime import date, timedelta
from uuid import UUID

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from app.handler.whatsapp_report_send import process_and_send_report, process_and_send_tenant_report
from app.repositories.report_queries import ReportQueries
from app.core.logger import logger

scheduler = AsyncIOScheduler()


def _parse_notify_user_ids(notify_whatsapp_user) -> list[str]:
    """
    Parse the notify_whatsapp_user JSON field from the plants table.
    Handles: list of UUIDs, JSON string, None.
    Returns a list of user ID strings.
    """
    if notify_whatsapp_user is None:
        return []

    # If it's already a list (PostgreSQL JSONB auto-parsed)
    if isinstance(notify_whatsapp_user, list):
        return [str(uid) for uid in notify_whatsapp_user if uid]

    # If it's a JSON string
    if isinstance(notify_whatsapp_user, str):
        try:
            parsed = json.loads(notify_whatsapp_user)
            if isinstance(parsed, list):
                return [str(uid) for uid in parsed if uid]
        except (ValueError, TypeError):
            pass
        return []

    return []


async def send_daily_reports():
    """
    Main scheduler job:
    1. Fetch all active plants that have notify_whatsapp_user configured
    2. For each plant, resolve the user IDs to phone numbers
    3. Send the report to each user
    """
    try:
        # Yesterday's report (most common for daily cron)
        report_date = date(2026,7,5)

        logger.info("=== DAILY REPORT SCHEDULER START — date=%s ===", report_date)

        # Step 1: Get all plants with notify users
        plants = await ReportQueries.get_all_plants_with_notify_users()

        if not plants:
            logger.info("No plants with notify_whatsapp_user configured — nothing to send")
            return

        logger.info("Found %d plants with notify users", len(plants))

        total_sent = 0
        total_failed = 0

        for plant in plants:
            plant_id = plant["id"]
            plant_name = plant.get("plant_name", "Unknown")

            # Step 2: Parse user IDs from JSON field
            raw_notify = plant.get("daily_reports")  # daiky_reports
            logger.info(
                "Plant %s — raw notify_users: %s (type=%s)",
                plant_name, raw_notify, type(raw_notify).__name__,
            )
            user_ids = _parse_notify_user_ids(raw_notify)

            if not user_ids:
                logger.info("Plant %s (%s) — no notify users after parsing, skipping", plant_name, plant_id)
                continue

            logger.info(
                "Plant %s (%s) — %d notify users: %s",
                plant_name, plant_id, len(user_ids), user_ids,
            )

            # Step 3: Fetch user details (phone numbers)
            try:
                users = await ReportQueries.get_users_by_ids(
                    [UUID(uid) for uid in user_ids]
                )
            except Exception:
                logger.exception(
                    "Failed fetching users for plant %s — skipping", plant_name
                )
                total_failed += 1
                continue

            if not users:
                logger.warning(
                    "Plant %s — notify users configured but none found/active in DB",
                    plant_name,
                )
                continue

            # Step 4: Send report to each user
            for user in users:
                phone = user.get("phone", "")
                user_name = user.get("full_name", "Unknown")

                if not phone:
                    logger.warning(
                        "User %s (%s) — no phone number, skipping",
                        user_name, user.get("id"),
                    )
                    continue

                try:
                    logger.info(
                        "Sending report: plant=%s → user=%s phone=%s",
                        plant_name, user_name, phone,
                    )

                    await process_and_send_report(
                        plant_id=UUID(str(plant_id)),
                        to_number=phone,
                        report_date=report_date,
                    )

                    total_sent += 1
                    logger.info(
                        "Report sent: plant=%s → user=%s",
                        plant_name, user_name,
                    )

                except Exception:
                    total_failed += 1
                    logger.exception(
                        "Failed sending report: plant=%s → user=%s",
                        plant_name, user_name,
                    )

        logger.info(
            "=== DAILY REPORT SCHEDULER DONE — sent=%d failed=%d ===",
            total_sent, total_failed,
        )

    except Exception:
        logger.exception("Daily report scheduler encountered a fatal error")


async def send_tenant_daily_reports():
    """
    Tenant-level scheduler job (runs after plant reports):
    1. Fetch all active tenants that have daily_reports configured
    2. Parse user IDs from the tenant's daily_reports JSON field
    3. Resolve user IDs to phone numbers
    4. Send tenant report (aggregate stats + plant breakdown) to each user
    """
    try:
        report_date = date(2026, 7, 5)

        logger.info("=== TENANT DAILY REPORT SCHEDULER START — date=%s ===", report_date)

        # Step 1: Get all tenants with daily_reports configured
        tenants = await ReportQueries.get_all_tenants_for_tenant_report()

        if not tenants:
            logger.info("No tenants with daily_reports configured — nothing to send")
            return

        logger.info("Found %d tenants with daily_reports", len(tenants))

        total_sent = 0
        total_failed = 0

        for tenant in tenants:
            tenant_id = tenant["id"]
            tenant_name = tenant.get("name", "Unknown")

            # Step 2: Parse user IDs from the tenant's daily_reports JSON field
            raw_notify = tenant.get("daily_reports")
            logger.info(
                "Tenant %s — raw daily_reports: %s (type=%s)",
                tenant_name, raw_notify, type(raw_notify).__name__,
            )
            user_ids = _parse_notify_user_ids(raw_notify)

            if not user_ids:
                logger.info(
                    "Tenant %s (%s) — no notify users after parsing, skipping",
                    tenant_name, tenant_id,
                )
                continue

            logger.info(
                "Tenant %s (%s) — %d notify users: %s",
                tenant_name, tenant_id, len(user_ids), user_ids,
            )

            # Step 3: Fetch user details (phone numbers)
            try:
                users = await ReportQueries.get_users_by_ids(
                    [UUID(uid) for uid in user_ids]
                )
            except Exception:
                logger.exception(
                    "Failed fetching users for tenant %s — skipping", tenant_name
                )
                total_failed += 1
                continue

            if not users:
                logger.warning(
                    "Tenant %s — notify users configured but none found/active in DB",
                    tenant_name,
                )
                continue

            # Step 4: Send tenant report to each user
            for user in users:
                phone = user.get("phone", "")
                user_name = user.get("full_name", "Unknown")

                if not phone:
                    logger.warning(
                        "User %s (%s) — no phone number, skipping",
                        user_name, user.get("id"),
                    )
                    continue

                try:
                    logger.info(
                        "Sending tenant report: tenant=%s → user=%s phone=%s",
                        tenant_name, user_name, phone,
                    )

                    await process_and_send_tenant_report(
                        tenant_id=UUID(str(tenant_id)),
                        to_number=phone,
                        report_date=report_date,
                    )

                    total_sent += 1
                    logger.info(
                        "Tenant report sent: tenant=%s → user=%s",
                        tenant_name, user_name,
                    )

                except Exception:
                    total_failed += 1
                    logger.exception(
                        "Failed sending tenant report: tenant=%s → user=%s",
                        tenant_name, user_name,
                    )

        logger.info(
            "=== TENANT DAILY REPORT SCHEDULER DONE — sent=%d failed=%d ===",
            total_sent, total_failed,
        )

    except Exception:
        logger.exception("Tenant daily report scheduler encountered a fatal error")


def start_scheduler():
    print("start scheduler")

    # Plant-level daily reports
    scheduler.add_job(
        send_daily_reports,
        CronTrigger(second=30),  # Runs every day at 9:00 PM(after an day we send an report)
        id="daily_plant_reports",
        replace_existing=True,
    )

    # Tenant-level daily reports (runs after plant reports)
    scheduler.add_job(
        send_tenant_daily_reports,
        CronTrigger(second=45),  # Runs 15 seconds after plant reports
        id="daily_tenant_reports",
        replace_existing=True,
    )

    scheduler.start()
    logger.info("Scheduler started — daily plant + tenant reports configured")