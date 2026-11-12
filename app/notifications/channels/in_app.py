from .base import BaseNotificationChannel


class InAppNotificationChannel(BaseNotificationChannel):

    def send(
        self,
        *,
        destination,
        title,
        message,
        payload=None,
    ):

        # The Notification record itself is the
        # persistent in-app message.

        return {
            "success": True,
            "provider_reference": "DATABASE",
        }