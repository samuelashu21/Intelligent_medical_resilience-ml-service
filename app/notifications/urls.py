from django.urls import path

from apps.notifications.views import (
    NotificationListAPIView,
    NotificationDetailAPIView,
    MarkNotificationReadAPIView,
    MarkAllNotificationsReadAPIView,
    NotificationUnreadCountAPIView,
    NotificationPreferenceListAPIView,
    NotificationPreferenceUpsertAPIView,
)


urlpatterns = [

    path(
        "",
        NotificationListAPIView.as_view(),
        name="notification-list",
    ),

    path(
        "unread-count/",
        NotificationUnreadCountAPIView.as_view(),
        name="notification-unread-count",
    ),

    path(
        "mark-all-read/",
        MarkAllNotificationsReadAPIView.as_view(),
        name="notification-mark-all-read",
    ),

    path(
        "<uuid:notification_id>/",
        NotificationDetailAPIView.as_view(),
        name="notification-detail",
    ),

    path(
        "<uuid:notification_id>/read/",
        MarkNotificationReadAPIView.as_view(),
        name="notification-mark-read",
    ),

    path(
        "preferences/",
        NotificationPreferenceListAPIView.as_view(),
        name="notification-preferences",
    ),

    path(
        "preferences/update/",
        NotificationPreferenceUpsertAPIView.as_view(),
        name="notification-preferences-update",
    ),
]