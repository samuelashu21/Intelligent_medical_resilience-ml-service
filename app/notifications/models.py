import uuid

from django.conf import settings
from django.db import models

from .constants import (
    NotificationChannel,
    NotificationPriority,
    NotificationStatus,
    DeliveryStatus,
    NotificationEvent,
)


class Notification(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )

    event_type = models.CharField(
        max_length=60,
        choices=NotificationEvent.CHOICES,
        db_index=True,
    )

    title = models.CharField(
        max_length=255,
    )

    message = models.TextField()

    payload = models.JSONField(
        default=dict,
        blank=True,
    )

    priority = models.CharField(
        max_length=20,
        choices=NotificationPriority.CHOICES,
        default=NotificationPriority.NORMAL,
        db_index=True,
    )

    status = models.CharField(
        max_length=30,
        choices=NotificationStatus.CHOICES,
        default=NotificationStatus.PENDING,
        db_index=True,
    )

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="notifications",
    )

    facility = models.ForeignKey(
        "facilities.Facility",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="notifications",
    )

    idempotency_key = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        unique=True,
    )

    is_read = models.BooleanField(
        default=False,
        db_index=True,
    )

    read_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["-created_at"]

        indexes = [
            models.Index(
                fields=["recipient", "is_read", "created_at"]
            ),
            models.Index(
                fields=["recipient", "event_type", "created_at"]
            ),
            models.Index(
                fields=["status", "created_at"]
            ),
        ]

    def __str__(self):
        return (
            f"{self.event_type} - "
            f"{self.recipient_id}"
        )


class NotificationPreference(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notification_preferences",
    )

    event_type = models.CharField(
        max_length=60,
        choices=NotificationEvent.CHOICES,
    )

    channel = models.CharField(
        max_length=20,
        choices=NotificationChannel.CHOICES,
    )

    enabled = models.BooleanField(
        default=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "event_type", "channel"],
                name="unique_user_event_channel_preference",
            )
        ]

        indexes = [
            models.Index(
                fields=["user", "event_type", "channel"]
            )
        ]

    def __str__(self):
        return (
            f"{self.user_id}: "
            f"{self.event_type} / {self.channel}"
        )


class NotificationDelivery(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    notification = models.ForeignKey(
        Notification,
        on_delete=models.CASCADE,
        related_name="deliveries",
    )

    channel = models.CharField(
        max_length=20,
        choices=NotificationChannel.CHOICES,
    )

    status = models.CharField(
        max_length=20,
        choices=DeliveryStatus.CHOICES,
        default=DeliveryStatus.PENDING,
        db_index=True,
    )

    destination = models.CharField(
        max_length=255,
        blank=True,
    )

    attempts = models.PositiveIntegerField(
        default=0,
    )

    provider_reference = models.CharField(
        max_length=255,
        blank=True,
    )

    error_message = models.TextField(
        blank=True,
    )

    next_retry_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    sent_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["notification", "channel"],
                name="unique_notification_delivery_channel",
            )
        ]

        indexes = [
            models.Index(
                fields=["status", "next_retry_at"]
            )
        ]

    def __str__(self):
        return (
            f"{self.notification_id} - "
            f"{self.channel} - {self.status}"
        )

class NotificationTemplate(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    event_type = models.CharField(
        max_length=60,
        choices=NotificationEvent.CHOICES,
    )

    channel = models.CharField(
        max_length=20,
        choices=NotificationChannel.CHOICES,
    )

    version = models.PositiveIntegerField(
        default=1,
    )

    title_template = models.CharField(
        max_length=255,
    )

    message_template = models.TextField()

    is_active = models.BooleanField(
        default=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "event_type",
                    "channel",
                    "version",
                ],
                name="unique_notification_template_version",
            )
        ]

        indexes = [
            models.Index(
                fields=["event_type", "channel", "is_active"]
            )
        ]

    def __str__(self):
        return (
            f"{self.event_type} / "
            f"{self.channel} / v{self.version}"
        )    