from django.contrib import admin

from .models import (
    Notification,
    NotificationPreference,
    NotificationDelivery,
    NotificationTemplate,
)


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "recipient",
        "event_type",
        "priority",
        "status",
        "is_read",
        "created_at",
    )

    list_filter = (
        "event_type",
        "priority",
        "status",
        "is_read",
    )

    search_fields = (
        "recipient__email",
        "title",
        "message",
    )

    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
    )


@admin.register(NotificationPreference)
class NotificationPreferenceAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "event_type",
        "channel",
        "enabled",
    )

    list_filter = (
        "event_type",
        "channel",
        "enabled",
    )

    search_fields = (
        "user__email",
    )


@admin.register(NotificationDelivery)
class NotificationDeliveryAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "notification",
        "channel",
        "status",
        "attempts",
        "sent_at",
    )

    list_filter = (
        "channel",
        "status",
    )

    search_fields = (
        "destination",
        "provider_reference",
    )

    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
    )


@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):

    list_display = (
        "event_type",
        "channel",
        "version",
        "is_active",
        "updated_at",
    )

    list_filter = (
        "event_type",
        "channel",
        "is_active",
    )

    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
    )