from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi import status
from twilio.base.exceptions import TwilioRestException

from app.core.config import settings
from app.notifications.channels.sms import provider
from app.notifications.channels.sms.provider import SMSProvider


@pytest.mark.anyio
async def test_send_sms(monkeypatch):
    mock_message = MagicMock()
    mock_message.sid = "SM123456789"

    mock_create = AsyncMock(
        return_value=mock_message,
    )

    mock_client = MagicMock()
    mock_client.messages.create_async = mock_create

    monkeypatch.setattr(
        provider,
        "Client",
        MagicMock(return_value=mock_client),
    )
    monkeypatch.setattr(
        provider,
        "AsyncTwilioHttpClient",
        MagicMock(),
    )

    sms_provider = SMSProvider()

    result = await sms_provider.send_sms(
        recipient="+919876543210",
        body="Test SMS",
    )

    mock_create.assert_awaited_once_with(
        to="+919876543210",
        from_=settings.twilio_phone_number,
        body="Test SMS",
    )

    assert result == "SM123456789"


@pytest.mark.anyio
async def test_send_sms_failure(monkeypatch):
    mock_create = AsyncMock(
        side_effect=TwilioRestException(
            status=status.HTTP_400_BAD_REQUEST,
            uri="/Messages",
            msg="SMS sending failed",
        )
    )

    mock_client = MagicMock()
    mock_client.messages.create_async = mock_create

    monkeypatch.setattr(
        provider,
        "Client",
        MagicMock(return_value=mock_client),
    )
    monkeypatch.setattr(
        provider,
        "AsyncTwilioHttpClient",
        MagicMock(),
    )

    sms_provider = SMSProvider()

    with pytest.raises(
        TwilioRestException,
        match="SMS sending failed",
    ):
        await sms_provider.send_sms(
            recipient="+919876543210",
            body="SMS Failure Test",
        )

    mock_create.assert_awaited_once_with(
        to="+919876543210",
        from_=settings.twilio_phone_number,
        body="SMS Failure Test",
    )
