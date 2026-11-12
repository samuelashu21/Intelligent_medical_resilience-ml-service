from abc import ABC, abstractmethod


class BaseNotificationChannel(ABC):

    @abstractmethod
    def send(
        self,
        *,
        destination: str,
        title: str,
        message: str,
        payload: dict | None = None,
    ) -> dict:
        """
        Send a notification.

        Returns:
            {
                "success": bool,
                "provider_reference": str
            }
        """
        raise NotImplementedError