from django.db import transaction

from apps.notifications.models import (
    Notification,
    NotificationDelivery,
)

from apps.notifications.constants import (
    NotificationChannel,
    NotificationStatus,
    DeliveryStatus,
    NotificationPriority,
)

from apps.notifications.services.preference_service import (
    is_channel_enabled,
)

from apps.notifications.services.recipient_service import (
    get_notification_destination,
)


SUPPORTED_CHANNELS = {
    value
    for value, _ in NotificationChannel.CHOICES
}


def create_notification(
    *,
    recipient,
    event_type,
    title,
    message,
    channels=None,
    priority=NotificationPriority.NORMAL,
    payload=None,
    organization=None,
    facility=None,
    idempotency_key=None,
):

    if channels is None:
        channels = [
            NotificationChannel.IN_APP,
        ]

    channels = list(dict.fromkeys(channels))

    invalid_channels = set(channels) - SUPPORTED_CHANNELS

    if invalid_channels:
        raise ValueError(
            f"Unsupported channels: {invalid_channels}"
        )

    if not title.strip():
        raise ValueError("Notification title is required.")

    if not message.strip():
        raise ValueError("Notification message is required.")

    if priority not in {
        value
        for value, _ in NotificationPriority.CHOICES
    }:
        raise ValueError("Invalid notification priority.")

    with transaction.atomic():

        if idempotency_key:
            existing = (
                Notification.objects.filter(
                    idempotency_key=idempotency_key
                ).first()
            )

            if existing:
                return existing

        notification = Notification.objects.create(
            recipient=recipient,
            event_type=event_type,
            title=title,
            message=message,
            priority=priority,
            payload=payload or {},
            organization=organization,
            facility=facility,
            idempotency_key=idempotency_key,
            status=NotificationStatus.PENDING,
        )

        delivery_ids = []

        for channel in channels:

            enabled = is_channel_enabled(
                user=recipient,
                event_type=event_type,
                channel=channel,
                priority=priority,
            )

            destination = get_notification_destination(
                user=recipient,
                channel=channel,
            )

            delivery = NotificationDelivery.objects.create(
                notification=notification,
                channel=channel,
                destination=destination,
                status=(
                    DeliveryStatus.PENDING
                    if enabled and (
                        channel == NotificationChannel.IN_APP
                        or destination
                    )
                    else DeliveryStatus.SKIPPED
                ),
                error_message=(
                    "Disabled by recipient preference."
                    if not enabled
                    else (
                        "Recipient destination is missing."
                        if channel != NotificationChannel.IN_APP
                        and not destination
                        else ""
                    )
                ),
            )

            if delivery.status == DeliveryStatus.PENDING:
                delivery_ids.append(str(delivery.id))

        # Dispatch only after the database transaction commits.
        if delivery_ids:
            from apps.notifications.tasks.delivery_tasks import (
                dispatch_notification_deliveries,
            )

            transaction.on_commit(
                lambda ids=delivery_ids: (
                    dispatch_notification_deliveries.delay(ids)
                )
            )

        else:
            notification.status = NotificationStatus.FAILED
            notification.save(
                update_fields=["status", "updated_at"]
            )

    return notification