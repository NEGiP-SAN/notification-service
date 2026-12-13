from abc import ABC, abstractmethod

from app.notifications.models import Notification


class BaseNotificationService(ABC):
    @abstractmethod
    async def send(self, notification: Notification) -> None:
        """Send a notification through the respective channel"""

        ...
