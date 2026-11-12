from apps.notifications.constants import (
    NotificationChannel,
)

from apps.notifications.channels.in_app import (
    InAppNotificationChannel,
)

from apps.notifications.channels.email import (
    EmailNotificationChannel,
)

from apps.notifications.channels.sms import (
    SMSNotificationChannel,
)


def get_channel_adapter(channel):

    adapters = {
        NotificationChannel.IN_APP: InAppNotificationChannel,
        NotificationChannel.EMAIL: EmailNotificationChannel,
        NotificationChannel.SMS: SMSNotificationChannel,
    }

    adapter_class = adapters.get(channel)

    if adapter_class is None:
        raise ValueError(
            f"Unsupported channel: {channel}"
        )

    return adapter_class()


def deliver_notification(delivery):

    adapter = get_channel_adapter(
        delivery.channel
    )

    notification = delivery.notification

    return adapter.send(
        destination=delivery.destination,
        title=notification.title,
        message=notification.message,
        payload=notification.payload,
    )