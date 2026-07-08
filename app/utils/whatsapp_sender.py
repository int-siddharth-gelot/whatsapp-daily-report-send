import os
import httpx

from app.core.config import settings
from app.core.logger import logger


class WhatsAppSender:

    MAX_CHUNK = 1500

    def __init__(self):
        self.base_url = settings.OPENWA_URL
        self.api_key = settings.OPENWA_API_KEY
        self.session_id = settings.OPENWA_SESSION_ID

    def send_report(
        self,
        to_number: str,
        message_text: str,
        report_url: str | None = None,
        pdf_path: str | None = None,
    ):

        try:

            chat_id = self._format_chat_id(to_number)

            # When we have a local PDF file, send ONLY the document
            # with the text as caption (avoids duplicate messages)
            if pdf_path and os.path.isfile(pdf_path):
                self._send_document(
                    chat_id=chat_id,
                    document_url=report_url,
                    pdf_path=pdf_path,
                    caption=message_text[:1024],  # OpenWA caption limit
                )
                return {
                    "status": "success",
                    "to": chat_id,
                }

            # Fallback: send as plain text message(s)
            chunks = self._split_message(message_text)

            for index, chunk in enumerate(chunks):

                response = httpx.post(
                    f"{self.base_url}/api/sessions/{self.session_id}/messages/send-text",
                    headers={
                        "X-API-Key": self.api_key,
                        "Content-Type": "application/json",
                    },
                    json={
                        "chatId": chat_id,
                        "text": chunk,
                        "mentions": [],
                    },
                    timeout=30,
                )

                response.raise_for_status()

                logger.info(
                    "Message %d/%d sent successfully",
                    index + 1,
                    len(chunks),
                )

            return {
                "status": "success",
                "to": chat_id,
            }

        except Exception as e:
            logger.exception("OpenWA send failed: %s", e)
            raise

    def _split_message(self, text: str) -> list[str]:

        if len(text) <= self.MAX_CHUNK:
            return [text]

        chunks = []
        remaining = text

        while remaining:

            if len(remaining) <= self.MAX_CHUNK:
                chunks.append(remaining)
                break

            cut = remaining.rfind("\n\n", 0, self.MAX_CHUNK)

            if cut <= 0:
                cut = remaining.rfind("\n", 0, self.MAX_CHUNK)

            if cut <= 0:
                cut = remaining.rfind(" ", 0, self.MAX_CHUNK)

            if cut <= 0:
                cut = self.MAX_CHUNK

            chunks.append(remaining[:cut].rstrip())
            remaining = remaining[cut:].lstrip()

        return chunks

    def _format_chat_id(self, number: str) -> str:

        number = number.replace("@c.us", "")

        if len(number) == 10:
            number = "91" + number

        return f"{number}@c.us"

    def _send_document(
        self,
        chat_id: str,
        document_url: str | None = None,
        pdf_path: str | None = None,
        caption: str = "",
        mimetype: str = "application/pdf",
        filename: str | None = None,
    ):
        """
        Send a document (PDF) via the OpenWA send-document API.
        Prefers base64 from local file; falls back to URL.
        """
        if not filename:
            if pdf_path:
                filename = os.path.basename(pdf_path)
            elif document_url:
                filename = self._extract_filename(document_url)
            else:
                filename = "solar_report.pdf"

        payload = {
            "chatId": chat_id,
            "mimetype": mimetype,
            "filename": filename,
            "caption": caption,
            "mentions": [],
        }

        # Prefer base64 (local file) — no need for OpenWA to fetch via URL
        if pdf_path and os.path.isfile(pdf_path):
            import base64
            with open(pdf_path, "rb") as f:
                pdf_bytes = f.read()
            pdf_b64 = base64.b64encode(pdf_bytes).decode("utf-8")
            payload["base64"] = pdf_b64
            logger.info(
                "Sending document (base64) to %s — file=%s size=%d bytes",
                chat_id, filename, len(pdf_bytes),
            )
        elif document_url:
            payload["url"] = document_url
            logger.info(
                "Sending document (url) to %s — file=%s url=%s",
                chat_id, filename, document_url,
            )
        else:
            raise ValueError("Either pdf_path or document_url is required")

        response = httpx.post(
            f"{self.base_url}/api/sessions/{self.session_id}/messages/send-document",
            headers={
                "X-API-Key": self.api_key,
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=120,
        )

        if response.status_code >= 400:
            logger.error(
                "OpenWA send-document failed: status=%s body=%s",
                response.status_code, response.text[:500],
            )
        response.raise_for_status()

        logger.info(
            "Document sent successfully to %s — file=%s",
            chat_id, filename,
        )

        return response.json()

    @staticmethod
    def _extract_filename(url: str) -> str:
        """Extract filename from a URL path, fallback to a default."""
        from urllib.parse import urlparse

        path = urlparse(url).path
        name = path.rsplit("/", 1)[-1] if "/" in path else ""
        return name if name else "solar_report.pdf"