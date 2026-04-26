from fastapi import APIRouter, HTTPException

from app.schemas.dataset import DatasetInfoResponse, DatasetListResponse, PartitionRequest, PartitionResponse
from app.services.dataset_service import dataset_service


router = APIRouter()


@router.get("/datasets", response_model=DatasetListResponse)
async def list_datasets() -> DatasetListResponse:
    return DatasetListResponse(datasets=dataset_service.list_datasets())


@router.get("/datasets/{dataset_name}", response_model=DatasetInfoResponse)
async def get_dataset(dataset_name: str) -> DatasetInfoResponse:
    try:
        return dataset_service.get_dataset_info(dataset_name)
    except (KeyError, FileNotFoundError) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/datasets/partition", response_model=PartitionResponse)
async def partition_dataset(request: PartitionRequest) -> PartitionResponse:
    try:
        return dataset_service.partition_preview(
            dataset_name=request.dataset_name,
            party_count=request.party_count,
            seed=request.seed,
            strategy=request.strategy,
        )
    except (KeyError, FileNotFoundError) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
