from fastapi import (
    APIRouter,
    HTTPException,
)

from app.anomaly.schemas import (
    AnomalyDetectionRequest,
    AnomalyDetectionResponse,
    AnomalyResult,
)

from app.anomaly.inference import (
    detect_anomalies,
)


router = APIRouter(
    prefix="/api/v1/anomaly",
    tags=["Anomaly Detection"],
)


@router.post(
    "/detect",
    response_model=AnomalyDetectionResponse,
)
def detect_supply_chain_anomalies(
    request: AnomalyDetectionRequest,
):

    try:

        records = [
            item.model_dump()
            for item in request.observations
        ]

        import pandas as pd

        df = pd.DataFrame(records)

        result = detect_anomalies(
            df
        )

        anomalies = result[
            result["severity"] != "NORMAL"
        ]

        output = []

        for _, row in anomalies.iterrows():

            output.append(
                AnomalyResult(
                    facility_id=str(
                        row["facility_id"]
                    ),
                    medicine_id=str(
                        row["medicine_id"]
                    ),
                    observation_date=str(
                        row["observation_date"]
                    ),
                    is_ml_anomaly=bool(
                        row["is_ml_anomaly"]
                    ),
                    anomaly_category=str(
                        row["anomaly_category"]
                    ),
                    severity=str(
                        row["severity"]
                    ),
                    anomaly_severity_score=(
                        None
                        if pd.isna(
                            row["anomaly_severity_score"]
                        )
                        else float(
                            row["anomaly_severity_score"]
                        )
                    ),
                    explanations=list(
                        row["explanations"]
                    ),
                )
            )

        return AnomalyDetectionResponse(
            total_observations=len(result),
            anomalies_detected=len(output),
            results=output,
        )

    except FileNotFoundError as exc:

        raise HTTPException(
            status_code=503,
            detail=str(exc),
        )

    except ValueError as exc:

        raise HTTPException(
            status_code=422,
            detail=str(exc),
        )