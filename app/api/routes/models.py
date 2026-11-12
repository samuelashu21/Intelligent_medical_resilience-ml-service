from fastapi import APIRouter, Depends, HTTPException

from app.core.security import verify_ml_service_key

from app.services.model_registry import model_registry


router = APIRouter(
    prefix="/models",
    tags=["Model Registry"],
    dependencies=[Depends(verify_ml_service_key)],
)


@router.get("/")
def list_registered_models():

    return {
        "success": True,
        "models": model_registry.list_models(),
    }


@router.get("/{model_name}/{model_version}")
def get_model(
    model_name: str,
    model_version: str,
):

    try:

        metadata = model_registry.get_model_metadata(
            model_name=model_name,
            model_version=model_version,
        )

        return {
            "success": True,
            "model": metadata,
        }

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Model version not found.",
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )