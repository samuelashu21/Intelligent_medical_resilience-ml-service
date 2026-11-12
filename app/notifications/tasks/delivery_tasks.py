from celery import shared_task

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from datetime import timedelta

from apps.notifications.models import (
    Notification,
    NotificationDelivery,
)

from apps.notifications.constants import (
    NotificationStatus,
    DeliveryStatus,
)

from apps.notifications.services.delivery_service import (
    deliver_notification,
)


def update_notification_status(notification_id):

    notification = Notification.objects.get(
        id=notification_id
    )

    deliveries = list(
        notification.deliveries.all()
    )

    if not deliveries:
        notification.status = NotificationStatus.FAILED

    elif all(
        item.status == DeliveryStatus.SENT
        for item in deliveries
    ):
        notification.status = NotificationStatus.SENT

    elif all(
        item.status in {
            DeliveryStatus.FAILED,
            DeliveryStatus.SKIPPED,
        }
        for item in deliveries
    ):
        notification.status = NotificationStatus.FAILED

    elif any(
        item.status == DeliveryStatus.SENT
        for item in deliveries
    ) and all(
        item.status in {
            DeliveryStatus.SENT,
            DeliveryStatus.FAILED,
            DeliveryStatus.SKIPPED,
        }
        for item in deliveries
    ):
        notification.status = NotificationStatus.PARTIALLY_SENT

    elif any(
        item.status == DeliveryStatus.PROCESSING
        for item in deliveries
    ):
        notification.status = NotificationStatus.PROCESSING

    else:
        notification.status = NotificationStatus.PENDING

    notification.save(
        update_fields=["status", "updated_at"]
    )


@shared_task
def dispatch_notification_deliveries(delivery_ids):

    for delivery_id in delivery_ids:
        process_notification_delivery.delay(
            delivery_id
        )


@shared_task(
    bind=True,
    max_retries=5,
    default_retry_delay=60,
)
def process_notification_delivery(
    self,
    delivery_id,
):

    with transaction.atomic():

        delivery = (
            NotificationDelivery.objects
            .select_for_update()
            .select_related("notification")
            .filter(id=delivery_id)
            .first()
        )

        if delivery is None:
            return {
                "status": "NOT_FOUND",
                "delivery_id": delivery_id,
            }

        if delivery.status == DeliveryStatus.SENT:
            return {
                "status": "ALREADY_SENT",
                "delivery_id": delivery_id,
            }

        if delivery.status == DeliveryStatus.SKIPPED:
            return {
                "status": "SKIPPED",
                "delivery_id": delivery_id,
            }

        delivery.status = DeliveryStatus.PROCESSING
        delivery.attempts += 1
        delivery.error_message = ""

        delivery.save(
            update_fields=[
                "status",
                "attempts",
                "error_message",
                "updated_at",
            ]
        )

        notification_id = delivery.notification_id

    try:

        delivery = (
            NotificationDelivery.objects
            .select_related("notification")
            .get(id=delivery_id)
        )

        result = deliver_notification(delivery)

        if not result.get("success"):
            raise RuntimeError(
                "Notification provider did not confirm success."
            )

        delivery.status = DeliveryStatus.SENT

        delivery.provider_reference = (
            result.get("provider_reference", "")
        )

        delivery.sent_at = timezone.now()

        delivery.error_message = ""

        delivery.next_retry_at = None

        delivery.save(
            update_fields=[
                "status",
                "provider_reference",
                "sent_at",
                "error_message",
                "next_retry_at",
                "updated_at",
            ]
        )

        update_notification_status(
            notification_id
        )

        return {
            "status": "SENT",
            "delivery_id": delivery_id,
        }

    except Exception as exc:

        delivery = NotificationDelivery.objects.get(
            id=delivery_id
        )

        delivery.status = DeliveryStatus.FAILED

        delivery.error_message = str(exc)[:2000]

        delivery.save(
            update_fields=[
                "status",
                "error_message",
                "updated_at",
            ]
        )

        update_notification_status(
            notification_id
        )

        max_retries = settings.NOTIFICATION_MAX_RETRIES

        if self.request.retries < max_retries:

            retry_delay = (
                settings.NOTIFICATION_RETRY_DELAY
                * (2 ** self.request.retries)
            )

            delivery.next_retry_at = (
                timezone.now()
                + timedelta(seconds=retry_delay)
            )

            delivery.save(
                update_fields=[
                    "next_retry_at",
                    "updated_at",
                ]
            )

            raise self.retry(
                exc=exc,
                countdown=retry_delay,
                max_retries=max_retries,
            )

        return {
            "status": "FAILED",
            "delivery_id": delivery_id,
            "error": str(exc),
        }