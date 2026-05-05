from fastapi import APIRouter, HTTPException

from app.schemas.federated import FederatedTrainRequest, FederatedTrainResponse
from app.schemas.fl_experiment import (
    FLExperimentRecord,
    FLExperimentRecordListResponse,
    FLExperimentRunRequest,
)
from app.services.federated_service import federated_service
from app.services.fl_experiment_service import fl_experiment_service


router = APIRouter()


@router.post("/federated/train", response_model=FederatedTrainResponse)
async def federated_train(request: FederatedTrainRequest) -> FederatedTrainResponse:
    try:
        return federated_service.train(request)
    except (KeyError, ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/federated/experiments/run", response_model=FLExperimentRecord)
async def run_fl_experiment(request: FLExperimentRunRequest) -> FLExperimentRecord:
    try:
        return fl_experiment_service.run(request)
    except (KeyError, ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/federated/experiments/records", response_model=FLExperimentRecordListResponse)
async def list_fl_experiment_records() -> FLExperimentRecordListResponse:
    return fl_experiment_service.list_records()


@router.get("/federated/experiments/records/{experiment_id}", response_model=FLExperimentRecord)
async def get_fl_experiment_record(experiment_id: str) -> FLExperimentRecord:
    try:
        return fl_experiment_service.get_record(experiment_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
