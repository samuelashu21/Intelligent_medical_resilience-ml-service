from django.conf import settings

from .base import BaseNotificationChannel


class SMSNotificationChannel(BaseNotificationChannel):

    def send(
        self,
        *,
        destination,
        title,
        message,
        payload=None,
    ):

        backend = getattr(
            settings,
            "SMS_PROVIDER_BACKEND",
            None,
        )

        if not backend:
            raise RuntimeError(
                "SMS provider is not configured. "
                "Configure SMS_PROVIDER_BACKEND before enabling SMS delivery."
            )

        from django.utils.module_loading import import_string

        provider_class = import_string(backend)

        provider = provider_class()

        return provider.send(
            destination=destination,
            title=title,
            message=message,
            payload=payload or {},
        )