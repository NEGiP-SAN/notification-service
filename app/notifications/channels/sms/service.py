import logging

from app.notifications.channels.base import BaseNotificationService
from app.notifications.channels.sms.provider import SMSProvider
from app.notifications.models import Notification

logger = logging.getLogger(__name__)


class SMSService(BaseNotificationService):
    def __init__(self, provider: SMSProvider | None = None):
        self.provider = provider or SMSProvider()

    async def send(self, notification: Notification) -> None:
        message_sid = await self.provider.send_sms(
            recipient=notification.recipient,
            body=notification.body,
        )

        logger.info(
            "SMS submitted successfully",
            extra={
                "notification_id": notification.id,
                "message_sid": message_sid,
            },
        )
