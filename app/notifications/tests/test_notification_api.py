import pytest

from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.notifications.models import Notification

from apps.notifications.constants import (
    NotificationEvent,
)


@pytest.mark.django_db
def test_user_can_list_own_notifications():

    User = get_user_model()

    user = User.objects.create_user(
        username="apiuser",
        email="api@example.com",
        password="TestPassword123!",
    )

    Notification.objects.create(
        recipient=user,
        event_type=NotificationEvent.SYSTEM,
        title="My notification",
        message="My notification message.",
    )

    client = APIClient()
    client.force_authenticate(user=user)

    response = client.get(
        "/api/v1/notifications/"
    )

    assert response.status_code == 200


@pytest.mark.django_db
def test_user_cannot_access_other_user_notification():

    User = get_user_model()

    first_user = User.objects.create_user(
        username="apiuser1",
        email="api1@example.com",
        password="TestPassword123!",
    )

    second_user = User.objects.create_user(
        username="apiuser2",
        email="api2@example.com",
        password="TestPassword123!",
    )

    notification = Notification.objects.create(
        recipient=second_user,
        event_type=NotificationEvent.SYSTEM,
        title="Private notification",
        message="This belongs to another user.",
    )

    client = APIClient()
    client.force_authenticate(user=first_user)

    response = client.get(
        f"/api/v1/notifications/{notification.id}/"
    )

    assert response.status_code == 404