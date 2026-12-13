from app.notifications.channels.base import BaseNotificationService
from app.notifications.channels.email.service import EmailService
from app.notifications.channels.sms.service import SMSService
from app.notifications.models import NotificationChannel


def get_notification_services() -> dict[
    NotificationChannel,
    BaseNotificationService,
]:
    service = {
        NotificationChannel.EMAIL: EmailService(),
        NotificationChannel.SMS: SMSService(),
    }

    return service
