from unittest.mock import AsyncMock

import pytest
from fastapi import status
from twilio.base.exceptions import TwilioRestException

from app.notifications.channels.sms.service import SMSService
from app.notifications.models import Notification


@pytest.mark.anyio
async def test_send_sms_success():
    mock_provider = AsyncMock()

    service = SMSService(mock_provider)

    notification = Notification(
        recipient="+919876543210",
        title="Test title",
        body="Test SMS body",
    )

    await service.send(notification)

    mock_provider.send_sms.assert_awaited_once_with(
        recipient="+919876543210",
        body="Test SMS body",
    )


@pytest.mark.anyio
async def test_send_sms_failure():
    mock_provider = AsyncMock()

    # AsyncMock automatically creates child AsyncMocks
    # for accessed attributes like send_sms
    mock_provider.send_sms.side_effect = TwilioRestException(
        status=status.HTTP_400_BAD_REQUEST,
        uri="/Messages",
        msg="SMS sending failed",
    )

    service = SMSService(mock_provider)

    notification = Notification(
        recipient="+919876543210",
        title="Test title",
        body="Test SMS body",
    )

    with pytest.raises(
        TwilioRestException,
        match="SMS sending failed",
    ):
        await service.send(notification)

    mock_provider.send_sms.assert_awaited_once_with(
        recipient="+919876543210",
        body="Test SMS body",
    )
