from django.utils import timezone
from django.shortcuts import get_object_or_404

from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.notifications.models import (
    Notification,
    NotificationPreference,
)

from apps.notifications.serializers import (
    NotificationSerializer,
    NotificationPreferenceSerializer,
)


class NotificationListAPIView(
    generics.ListAPIView
):

    serializer_class = NotificationSerializer

    permission_classes = [
        IsAuthenticated,
    ]

    def get_queryset(self):

        return Notification.objects.filter(
            recipient=self.request.user
        ).select_related(
            "organization",
            "facility",
        ).order_by(
            "-created_at"
        )


class NotificationDetailAPIView(
    generics.RetrieveAPIView
):

    serializer_class = NotificationSerializer

    permission_classes = [
        IsAuthenticated,
    ]

    lookup_field = "id"

    def get_queryset(self):

        return Notification.objects.filter(
            recipient=self.request.user
        )


class MarkNotificationReadAPIView(
    APIView
):

    permission_classes = [
        IsAuthenticated,
    ]

    def post(self, request, notification_id):

        notification = get_object_or_404(
            Notification,
            id=notification_id,
            recipient=request.user,
        )

        if not notification.is_read:

            notification.is_read = True
            notification.read_at = timezone.now()

            notification.save(
                update_fields=[
                    "is_read",
                    "read_at",
                    "updated_at",
                ]
            )

        return Response({
            "message": "Notification marked as read.",
            "notification_id": str(notification.id),
        })


class MarkAllNotificationsReadAPIView(
    APIView
):

    permission_classes = [
        IsAuthenticated,
    ]

    def post(self, request):

        updated = (
            Notification.objects.filter(
                recipient=request.user,
                is_read=False,
            ).update(
                is_read=True,
                read_at=timezone.now(),
            )
        )

        return Response({
            "message": "Unread notifications marked as read.",
            "updated_count": updated,
        })


class NotificationUnreadCountAPIView(
    APIView
):

    permission_classes = [
        IsAuthenticated,
    ]

    def get(self, request):

        count = Notification.objects.filter(
            recipient=request.user,
            is_read=False,
        ).count()

        return Response({
            "unread_count": count,
        })


class NotificationPreferenceListAPIView(
    generics.ListAPIView
):

    serializer_class = NotificationPreferenceSerializer

    permission_classes = [
        IsAuthenticated,
    ]

    def get_queryset(self):

        return NotificationPreference.objects.filter(
            user=self.request.user
        )


class NotificationPreferenceUpsertAPIView(
    APIView
):

    permission_classes = [
        IsAuthenticated,
    ]

    def put(self, request):

        serializer = NotificationPreferenceSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        preference, _ = (
            NotificationPreference.objects.update_or_create(
                user=request.user,
                event_type=serializer.validated_data["event_type"],
                channel=serializer.validated_data["channel"],
                defaults={
                    "enabled": serializer.validated_data["enabled"],
                },
            )
        )

        return Response(
            NotificationPreferenceSerializer(
                preference
            ).data
        )