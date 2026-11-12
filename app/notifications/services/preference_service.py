from apps.notifications.models import NotificationPreference

from apps.notifications.constants import (
    NotificationChannel,
    NotificationPriority,
)


def is_channel_enabled(
    *,
    user,
    event_type,
    channel,
    priority=NotificationPriority.NORMAL,
):

    # Critical alerts always retain their in-app record.
    if (
        priority == NotificationPriority.CRITICAL
        and channel == NotificationChannel.IN_APP
    ):
        return True

    preference = (
        NotificationPreference.objects.filter(
            user=user,
            event_type=event_type,
            channel=channel,
        ).first()
    )

    # No saved preference means enabled by default.
    if preference is None:
        return True

    return preference.enabled


def update_notification_preference(
    *,
    user,
    event_type,
    channel,
    enabled,
):

    if channel not in {
        value
        for value, _ in NotificationChannel.CHOICES
    }:
        raise ValueError("Unsupported notification channel.")

    preference, _ = (
        NotificationPreference.objects.update_or_create(
            user=user,
            event_type=event_type,
            channel=channel,
            defaults={
                "enabled": enabled,
            },
        )
    )

    return preference