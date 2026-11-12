from rest_framework import serializers

from apps.notifications.models import (
    Notification,
    NotificationPreference,
)


class NotificationSerializer(serializers.ModelSerializer):

    class Meta:
        model = Notification

        fields = [
            "id",
            "event_type",
            "title",
            "message",
            "payload",
            "priority",
            "status",
            "is_read",
            "read_at",
            "organization",
            "facility",
            "created_at",
        ]

        read_only_fields = fields


class NotificationPreferenceSerializer(
    serializers.ModelSerializer
):

    class Meta:
        model = NotificationPreference

        fields = [
            "id",
            "event_type",
            "channel",
            "enabled",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]