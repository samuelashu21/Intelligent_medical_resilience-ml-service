import pytest

from unittest.mock import patch

from django.contrib.auth import get_user_model

from apps.notifications.services.notification_service import (
    create_notification,
)

from apps.notifications.models import (
    Notification,
    NotificationDelivery,
)

from apps.notifications.constants import (
    NotificationChannel,
    NotificationEvent,
)


@pytest.mark.django_db
def test_create_in_app_notification():

    User = get_user_model()

    user = User.objects.create_user(
        username="serviceuser",
        email="service@example.com",
        password="TestPassword123!",
    )

    with patch(
        "apps.notifications.tasks.delivery_tasks."
        "dispatch_notification_deliveries.delay"
    ) as dispatch:

        notification = create_notification(
            recipient=user,
            event_type=NotificationEvent.SYSTEM,
            title="Test notification",
            message="Notification infrastructure test.",
            channels=[NotificationChannel.IN_APP],
        )

    assert Notification.objects.count() == 1
    assert NotificationDelivery.objects.count() == 1

    assert notification.recipient == user

    dispatch.assert_called_once()


@pytest.mark.django_db
def test_idempotency_prevents_duplicate_notifications():

    User = get_user_model()

    user = User.objects.create_user(
        username="idempotentuser",
        email="idempotent@example.com",
        password="TestPassword123!",
    )

    with patch(
        "apps.notifications.tasks.delivery_tasks."
        "dispatch_notification_deliveries.delay"
    ):

        first = create_notification(
            recipient=user,
            event_type=NotificationEvent.SYSTEM,
            title="System notification",
            message="Testing idempotency.",
            idempotency_key="system-test-001",
        )

        second = create_notification(
            recipient=user,
            event_type=NotificationEvent.SYSTEM,
            title="System notification",
            message="Testing idempotency.",
            idempotency_key="system-test-001",
        )

    assert first.id == second.id
    assert Notification.objects.count() == 1