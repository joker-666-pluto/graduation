from fastapi import APIRouter, HTTPException

from app.schemas.analysis import (
    CorrelationRequest,
    CorrelationResponse,
    ExperimentRecord,
    ExperimentRecordListResponse,
    ExperimentRunRequest,
    ExperimentRunResponse,
    FrequencyRequest,
    FrequencyResponse,
    LinearRegressionRequest,
    LinearRegressionResponse,
    LogisticRegressionRequest,
    LogisticRegressionResponse,
    StatsRequest,
    StatsResponse,
)
from app.services.correlation_service import correlation_service
from app.services.experiment_service import experiment_service
from app.services.regression_service import regression_service
from app.services.stats_service import stats_service


router = APIRouter()


@router.post("/analysis/stats/mean", response_model=StatsResponse)
async def secure_mean(request: StatsRequest) -> StatsResponse:
    try:
        return stats_service.secure_mean(
            dataset_name=request.dataset_name,
            features=request.features,
            party_count=request.party_count,
            seed=request.seed,
            strategy=request.strategy,
        )
    except (KeyError, ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/analysis/stats/variance", response_model=StatsResponse)
async def secure_variance(request: StatsRequest) -> StatsResponse:
    try:
        return stats_service.secure_variance(
            dataset_name=request.dataset_name,
            features=request.features,
            party_count=request.party_count,
            seed=request.seed,
            strategy=request.strategy,
        )
    except (KeyError, ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/analysis/stats/frequency", response_model=FrequencyResponse)
async def secure_frequency(request: FrequencyRequest) -> FrequencyResponse:
    try:
        return stats_service.secure_frequency(
            dataset_name=request.dataset_name,
            feature=request.feature,
            party_count=request.party_count,
            seed=request.seed,
            strategy=request.strategy,
        )
    except (KeyError, ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/analysis/correlation/pearson", response_model=CorrelationResponse)
async def secure_correlation(request: CorrelationRequest) -> CorrelationResponse:
    try:
        return correlation_service.secure_pearson(
            dataset_name=request.dataset_name,
            feature_x=request.feature_x,
            feature_y=request.feature_y,
            party_count=request.party_count,
            seed=request.seed,
            strategy=request.strategy,
        )
    except (KeyError, ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/analysis/regression/linear", response_model=LinearRegressionResponse)
async def secure_linear_regression(request: LinearRegressionRequest) -> LinearRegressionResponse:
    try:
        return regression_service.secure_linear_regression(
            dataset_name=request.dataset_name,
            features=request.features,
            target_field=request.target_field,
            party_count=request.party_count,
            seed=request.seed,
            strategy=request.strategy,
            ridge_alpha=request.ridge_alpha,
        )
    except (KeyError, ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/analysis/regression/logistic", response_model=LogisticRegressionResponse)
async def secure_logistic_regression(request: LogisticRegressionRequest) -> LogisticRegressionResponse:
    try:
        return regression_service.secure_logistic_regression(
            dataset_name=request.dataset_name,
            features=request.features,
            target_field=request.target_field,
            party_count=request.party_count,
            seed=request.seed,
            strategy=request.strategy,
            learning_rate=request.learning_rate,
            epochs=request.epochs,
            l2_lambda=request.l2_lambda,
        )
    except (KeyError, ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/analysis/experiments/run", response_model=ExperimentRunResponse)
async def run_experiment(request: ExperimentRunRequest) -> ExperimentRunResponse:
    try:
        return experiment_service.run(request)
    except (KeyError, ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/analysis/experiments/records", response_model=ExperimentRecordListResponse)
async def list_experiment_records() -> ExperimentRecordListResponse:
    return experiment_service.list_records()


@router.get("/analysis/experiments/records/{experiment_id}", response_model=ExperimentRecord)
async def get_experiment_record(experiment_id: str) -> ExperimentRecord:
    try:
        return experiment_service.get_record(experiment_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
