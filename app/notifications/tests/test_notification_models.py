import pytest

from django.contrib.auth import get_user_model

from apps.notifications.models import (
    Notification,
    NotificationPreference,
    NotificationDelivery,
)

from apps.notifications.constants import (
    NotificationChannel,
    NotificationEvent,
    DeliveryStatus,
)


@pytest.mark.django_db
def test_create_notification():

    User = get_user_model()

    user = User.objects.create_user(
        username="pharmacist1",
        email="pharmacist@example.com",
        password="TestPassword123!",
    )

    notification = Notification.objects.create(
        recipient=user,
        event_type=NotificationEvent.LOW_STOCK,
        title="Low stock warning",
        message="Medicine stock is below the minimum level.",
    )

    assert notification.recipient == user
    assert notification.is_read is False


@pytest.mark.django_db
def test_create_notification_preference():

    User = get_user_model()

    user = User.objects.create_user(
        username="pharmacist2",
        email="pharmacist2@example.com",
        password="TestPassword123!",
    )

    preference = NotificationPreference.objects.create(
        user=user,
        event_type=NotificationEvent.LOW_STOCK,
        channel=NotificationChannel.EMAIL,
        enabled=False,
    )

    assert preference.enabled is False


@pytest.mark.django_db
def test_create_notification_delivery():

    User = get_user_model()

    user = User.objects.create_user(
        username="pharmacist3",
        email="pharmacist3@example.com",
        password="TestPassword123!",
    )

    notification = Notification.objects.create(
        recipient=user,
        event_type=NotificationEvent.SYSTEM,
        title="System update",
        message="A system update is available.",
    )

    delivery = NotificationDelivery.objects.create(
        notification=notification,
        channel=NotificationChannel.IN_APP,
        destination=str(user.pk),
        status=DeliveryStatus.PENDING,
    )

    assert delivery.status == DeliveryStatus.PENDING
    assert delivery.attempts == 0