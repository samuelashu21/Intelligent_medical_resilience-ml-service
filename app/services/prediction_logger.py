import logging
import uuid
import time

from contextlib import contextmanager


logger = logging.getLogger("mediresilience.predictions")


@contextmanager
def prediction_context(
    *,
    model_name: str,
    model_version: str,
    facility_id: str,
    medicine_id: str,
):

    prediction_id = str(uuid.uuid4())

    started = time.perf_counter()

    try:

        yield prediction_id

        duration_ms = (
            time.perf_counter() - started
        ) * 1000

        logger.info(
            (
                "prediction_completed "
                "prediction_id=%s model=%s version=%s "
                "facility_id=%s medicine_id=%s duration_ms=%.3f"
            ),
            prediction_id,
            model_name,
            model_version,
            facility_id,
            medicine_id,
            duration_ms,
        )

    except Exception:

        logger.exception(
            (
                "prediction_failed "
                "prediction_id=%s model=%s version=%s"
            ),
            prediction_id,
            model_name,
            model_version,
        )

        raise