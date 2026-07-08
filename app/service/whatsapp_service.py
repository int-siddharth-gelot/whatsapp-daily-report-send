from app.core.logger import logger
from app.utils.whatsapp_sender import WhatsAppSender


class WhatsAppService:

    def __init__(self):
        self.sender = WhatsAppSender()

    def send_report(
        self,
        to_number: str,
        message: str,
        report_url: str | None = None,
        pdf_path: str | None = None,
    ):

        logger.info(
            "Sending WhatsApp message to %s",
            to_number,
        )

        if not message and not report_url:
            raise ValueError(
                "Either message or report_url is required"
            )

        result = self.sender.send_report(
            to_number=to_number,
            message_text=message,
            report_url=report_url,
            pdf_path=pdf_path,
        )

        return {
            "status": result.get("status"),
            "to": result.get("to"),
            "url": report_url,
        }