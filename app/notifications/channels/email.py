from django.conf import settings
from django.core.mail import send_mail

from .base import BaseNotificationChannel


class EmailNotificationChannel(BaseNotificationChannel):

    def send(
        self,
        *,
        destination,
        title,
        message,
        payload=None,
    ):

        if not destination:
            raise ValueError(
                "Recipient email address is missing."
            )

        sent_count = send_mail(
            subject=title,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[destination],
            fail_silently=False,
        )

        if sent_count != 1:
            raise RuntimeError(
                "Email backend did not confirm the message submission."
            )

        return {
            "success": True,
            "provider_reference": "DJANGO_EMAIL_BACKEND",
        }