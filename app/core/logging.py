import logging
from logging.handlers import RotatingFileHandler

from app.core.config import settings


def configure_logging():

    settings.log_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    logger = logging.getLogger()

    logger.setLevel(settings.log_level.upper())

    if logger.handlers:
        return

    formatter = logging.Formatter(
        fmt=(
            "%(asctime)s | %(levelname)s | "
            "%(name)s | %(message)s"
        ),
    )

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    file_handler = RotatingFileHandler(
        settings.log_path,
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )

    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)