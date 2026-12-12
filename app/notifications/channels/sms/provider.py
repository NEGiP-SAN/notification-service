from twilio.http.async_http_client import AsyncTwilioHttpClient
from twilio.rest import Client

from app.core.config import settings


class SMSProvider:
    def __init__(self):
        http_client = AsyncTwilioHttpClient()

        self.client = Client(
            username=settings.twilio_account_sid,
            password=settings.twilio_auth_token.get_secret_value(),
            http_client=http_client,
        )

    async def send_sms(
        self,
        recipient: str,
        body: str,
    ) -> str:
        message = await self.client.messages.create_async(
            to=recipient,
            from_=settings.twilio_phone_number,
            body=body,
        )

        return message.sid
