from unittest.mock import AsyncMock

import pytest
from aiosmtplib import SMTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotificationNotFoundError
from app.notifications.models import (
    NotificationChannel,
    NotificationStatus,
)
from app.notifications.service import NotificationService
from tests.helpers import (
    create_notification,
    make_notification_data,
)

# =====================================================
#  Dispatch Notification Service Test
# =====================================================


@pytest.mark.anyio
async def test_dispatch_email_success(db_session):
    mock_email_service = AsyncMock()

    service = NotificationService(
        db_session,
        channel_services={
            NotificationChannel.EMAIL: mock_email_service,
        },
    )

    notification = await create_notification(
        db_session,
        recipient="test-user",
        channel=NotificationChannel.EMAIL,
        title="Test Notification",
    )

    await service.dispatch(notification)

    mock_email_service.send.assert_awaited_once_with(notification)


@pytest.mark.anyio
async def test_dispatch_email_failure(db_session):
    mock_email_service = AsyncMock()

    mock_email_service.send.side_effect = SMTPException("SMTP Error")

    service = NotificationService(
        db_session,
        channel_services={
            NotificationChannel.EMAIL: mock_email_service,
        },
    )

    notification = await create_notification(
        db_session,
        recipient="test-user",
        channel=NotificationChannel.EMAIL,
        title="Test Notification",
    )

    with pytest.raises(SMTPException, match="SMTP Error"):
        await service.dispatch(notification)

    mock_email_service.send.assert_awaited_once_with(notification)


# =====================================================
#  Create Notification Service Test
# =====================================================


@pytest.mark.anyio
async def test_create_notification_success(db_session):
    service = NotificationService(
        db_session,
        channel_services={},
    )

    data = make_notification_data(
        recipient="test-user",
        channel=NotificationChannel.EMAIL,
        title="Test notification",
        body="Test body",
    )

    notification = await service.create_notification(data)

    assert notification.id is not None
    assert notification.recipient == "test-user"
    assert notification.title == "Test notification"
    assert notification.body == "Test body"
    assert notification.status == NotificationStatus.PENDING
    assert notification.error_message is None


@pytest.mark.anyio
async def test_create_notification_rolls_back_on_failure():
    # spec restricts a mock to attributes
    # and methods available on a particular class
    session = AsyncMock(spec=AsyncSession)

    service = NotificationService(
        session,
        channel_services={},
    )

    # side_effect tells a mock what to do when it is called
    # It can raise an exception, return different values,
    # or execute a function
    service.repo.create = AsyncMock(
        side_effect=RuntimeError("Database error"),
    )

    data = make_notification_data()

    with pytest.raises(RuntimeError, match="Database error"):
        await service.create_notification(data)

    session.rollback.assert_awaited_once()
    session.commit.assert_not_awaited()


# =====================================================
#  Get Notification by ID Service Tests
# =====================================================


@pytest.mark.anyio
async def test_get_notification_success(
    db_session,
):
    service = NotificationService(
        db_session,
        channel_services={},
    )

    data = await create_notification(
        session=db_session,
        recipient="test-user",
        title="Welcome!",
    )

    notification = await service.get_notification(
        notification_id=data.id,
    )

    assert notification.id == data.id
    assert notification.recipient == "test-user"
    assert notification.title == "Welcome!"


@pytest.mark.anyio
async def test_get_notification_failure(db_session):
    service = NotificationService(
        db_session,
        channel_services={},
    )

    with pytest.raises(NotificationNotFoundError):
        await service.get_notification(3)


# =====================================================
#  List Notification of a User Service Tests
# =====================================================


@pytest.mark.anyio
async def test_list_notifications_success(db_session):
    service = NotificationService(
        db_session,
        channel_services={},
    )

    notification1 = await create_notification(
        db_session,
        recipient="test-user",
        title="Notification1",
        body="Test Notification1",
    )
    notification2 = await create_notification(
        db_session,
        recipient="test-user",
        title="Notification2",
        body="Test Notification2",
    )
    notification3 = await create_notification(
        db_session,
        recipient="test-user",
        title="Notification3",
        body="Test Notification3",
    )

    notifications = await service.list_notifications(
        recipient="test-user",
        limit=10,
        offset=0,
    )

    assert len(notifications) == 3
    assert all(
        notification in notifications
        for notification in (
            notification1,
            notification2,
            notification3,
        )
    )


@pytest.mark.anyio
async def test_list_notifications_failure(db_session):
    service = NotificationService(
        db_session,
        channel_services={},
    )

    notifications = await service.list_notifications(
        recipient="random-user",
        limit=10,
        offset=0,
    )

    assert notifications == []


# =====================================================
#  Mark Notification as Read Service Tests
# =====================================================


@pytest.mark.anyio
async def test_mark_as_read_success(db_session):
    service = NotificationService(
        db_session,
        channel_services={},
    )

    notification = await create_notification(
        db_session,
        recipient="test-user",
        title="Test Title",
    )

    assert notification.read_at is None

    updated_notification = await service.mark_as_read(
        notification_id=notification.id,
    )

    assert updated_notification.id == notification.id
    assert updated_notification.read_at is not None
    assert updated_notification.read_at.tzinfo is not None


@pytest.mark.anyio
async def test_mark_as_read_notification_not_found(
    db_session,
):
    service = NotificationService(
        db_session,
        channel_services={},
    )

    with pytest.raises(NotificationNotFoundError):
        await service.mark_as_read(notification_id=3)


@pytest.mark.anyio
async def test_mark_as_read_rolls_back_on_failure(
    db_session,
):
    session = AsyncMock(spec=AsyncSession)
    service = NotificationService(
        session,
        channel_services={},
    )

    service.repo.mark_as_read = AsyncMock(
        side_effect=RuntimeError("Database error"),
    )

    notification = await create_notification(db_session)

    # make get_by_id() return the notification
    # so the service does not raise NotificationNotFoundError
    service.repo.get_by_id = AsyncMock(
        return_value=notification,
    )

    with pytest.raises(RuntimeError, match="Database error"):
        await service.mark_as_read(notification.id)

    session.rollback.assert_awaited_once()
    session.commit.assert_not_awaited()
