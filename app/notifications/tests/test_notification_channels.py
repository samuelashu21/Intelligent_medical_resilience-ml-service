import pytest

from unittest.mock import patch

from apps.notifications.channels.email import (
    EmailNotificationChannel,
)

from apps.notifications.channels.in_app import (
    InAppNotificationChannel,
)


def test_in_app_channel():

    channel = InAppNotificationChannel()

    result = channel.send(
        destination="user-123",
        title="Test",
        message="Test message",
    )

    assert result["success"] is True
    assert result["provider_reference"] == "DATABASE"


@pytest.mark.django_db
def test_email_channel():

    channel = EmailNotificationChannel()

    with patch(
        "apps.notifications.channels.email.send_mail",
        return_value=1,
    ) as mocked_send:

        result = channel.send(
            destination="recipient@example.com",
            title="Test email",
            message="Testing email channel.",
        )

    assert result["success"] is True
    mocked_send.assert_called_once()


def test_email_channel_requires_destination():

    channel = EmailNotificationChannel()

    with pytest.raises(ValueError):

        channel.send(
            destination="",
            title="Test",
            message="Test",
        )