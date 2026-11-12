import pytest

from django.contrib.auth import get_user_model

from unittest.mock import patch

from apps.notifications.models import (
    Notification,
    NotificationDelivery,
)

from apps.notifications.constants import (
    NotificationChannel,
    NotificationEvent,
    NotificationStatus,
    DeliveryStatus,
)

from apps.notifications.tasks.delivery_tasks import (
    process_notification_delivery,
)


@pytest.mark.django_db
def test_successful_in_app_delivery():

    User = get_user_model()

    user = User.objects.create_user(
        username="taskuser",
        email="task@example.com",
        password="TestPassword123!",
    )

    notification = Notification.objects.create(
        recipient=user,
        event_type=NotificationEvent.SYSTEM,
        title="Task test",
        message="Testing delivery task.",
    )

    delivery = NotificationDelivery.objects.create(
        notification=notification,
        channel=NotificationChannel.IN_APP,
        destination=str(user.pk),
    )

    result = process_notification_delivery(
        delivery.id
    )

    delivery.refresh_from_db()
    notification.refresh_from_db()

    assert result["status"] == "SENT"
    assert delivery.status == DeliveryStatus.SENT
    assert notification.status == NotificationStatus.SENT


@pytest.mark.django_db
def test_delivery_not_sent_twice():

    User = get_user_model()

    user = User.objects.create_user(
        username="taskuser2",
        email="task2@example.com",
        password="TestPassword123!",
    )

    notification = Notification.objects.create(
        recipient=user,
        event_type=NotificationEvent.SYSTEM,
        title="Task test",
        message="Testing duplicate prevention.",
    )

    delivery = NotificationDelivery.objects.create(
        notification=notification,
        channel=NotificationChannel.IN_APP,
        destination=str(user.pk),
        status=DeliveryStatus.SENT,
    )

    with patch(
        "apps.notifications.tasks.delivery_tasks."
        "deliver_notification"
    ) as mocked_delivery:

        result = process_notification_delivery(
            delivery.id
        )

    assert result["status"] == "ALREADY_SENT"
    mocked_delivery.assert_not_called()