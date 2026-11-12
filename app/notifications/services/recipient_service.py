from apps.notifications.constants import NotificationChannel


def get_notification_destination(
    *,
    user,
    channel,
):

    if channel == NotificationChannel.IN_APP:
        return str(user.pk)

    if channel == NotificationChannel.EMAIL:
        return getattr(user, "email", "") or ""

    if channel == NotificationChannel.SMS:

        phone_number = getattr(
            user,
            "phone_number",
            "",
        )

        return phone_number or ""

    raise ValueError(
        f"Unsupported notification channel: {channel}"
    )