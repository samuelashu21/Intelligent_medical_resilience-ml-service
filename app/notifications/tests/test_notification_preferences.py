import pytest

from django.contrib.auth import get_user_model

from apps.notifications.services.preference_service import (
    is_channel_enabled,
    update_notification_preference,
)

from apps.notifications.constants import (
    NotificationChannel,
    NotificationEvent,
    NotificationPriority,
)


@pytest.mark.django_db
def test_default_preference_enabled():

    User = get_user_model()

    user = User.objects.create_user(
        username="preferenceuser",
        email="preference@example.com",
        password="TestPassword123!",
    )

    assert is_channel_enabled(
        user=user,
        event_type=NotificationEvent.LOW_STOCK,
        channel=NotificationChannel.EMAIL,
    ) is True


@pytest.mark.django_db
def test_disabled_preference():

    User = get_user_model()

    user = User.objects.create_user(
        username="preferenceuser2",
        email="preference2@example.com",
        password="TestPassword123!",
    )

    update_notification_preference(
        user=user,
        event_type=NotificationEvent.LOW_STOCK,
        channel=NotificationChannel.EMAIL,
        enabled=False,
    )

    assert is_channel_enabled(
        user=user,
        event_type=NotificationEvent.LOW_STOCK,
        channel=NotificationChannel.EMAIL,
    ) is False


@pytest.mark.django_db
def test_critical_alert_keeps_in_app_enabled():

    User = get_user_model()

    user = User.objects.create_user(
        username="criticaluser",
        email="critical@example.com",
        password="TestPassword123!",
    )

    update_notification_preference(
        user=user,
        event_type=NotificationEvent.STOCKOUT,
        channel=NotificationChannel.IN_APP,
        enabled=False,
    )

    assert is_channel_enabled(
        user=user,
        event_type=NotificationEvent.STOCKOUT,
        channel=NotificationChannel.IN_APP,
        priority=NotificationPriority.CRITICAL,
    ) is True