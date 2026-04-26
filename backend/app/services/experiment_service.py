from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from app.schemas.analysis import (
    ExperimentRecord,
    ExperimentRecordListResponse,
    ExperimentRecordSummary,
    ExperimentRunRequest,
    ExperimentRunResponse,
)
from app.services.correlation_service import correlation_service
from app.services.dataset_service import dataset_service
from app.services.regression_service import regression_service
from app.services.stats_service import stats_service

_DB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "experiments.db"

_CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS experiments (
    experiment_id    TEXT PRIMARY KEY,
    created_at       TEXT NOT NULL,
    task_type        TEXT NOT NULL,
    dataset_name     TEXT NOT NULL,
    party_count      INTEGER NOT NULL,
    strategy         TEXT NOT NULL,
    partition_preview TEXT NOT NULL,
    performance      TEXT NOT NULL,
    result           TEXT NOT NULL
);
"""


class ExperimentService:
    def __init__(self) -> None:
        self._conn = self._init_db()

    @staticmethod
    def _init_db() -> sqlite3.Connection:
        _DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(_DB_PATH))
        conn.row_factory = sqlite3.Row
        conn.execute(_CREATE_TABLE_SQL)
        conn.commit()
        return conn

    def _row_to_record(self, row: sqlite3.Row) -> ExperimentRecord:
        return ExperimentRecord(
            experiment_id=row["experiment_id"],
            created_at=row["created_at"],
            task_type=row["task_type"],
            dataset_name=row["dataset_name"],
            party_count=row["party_count"],
            strategy=row["strategy"],
            partition_preview=json.loads(row["partition_preview"]),
            performance=json.loads(row["performance"]),
            result=json.loads(row["result"]),
        )

    def run(self, request: ExperimentRunRequest) -> ExperimentRunResponse:
        partition_preview = dataset_service.partition_preview(
            dataset_name=request.dataset_name,
            party_count=request.party_count,
            seed=request.seed,
            strategy=request.strategy,
        )

        if request.task_type == "stats_mean":
            if not request.features:
                raise ValueError("stats_mean 任务需要提供 features。")
            result_model = stats_service.secure_mean(
                dataset_name=request.dataset_name,
                features=request.features,
                party_count=request.party_count,
                seed=request.seed,
                strategy=request.strategy,
            )
        elif request.task_type == "stats_variance":
            if not request.features:
                raise ValueError("stats_variance 任务需要提供 features。")
            result_model = stats_service.secure_variance(
                dataset_name=request.dataset_name,
                features=request.features,
                party_count=request.party_count,
                seed=request.seed,
                strategy=request.strategy,
            )
        elif request.task_type == "stats_frequency":
            if not request.feature:
                raise ValueError("stats_frequency 任务需要提供 feature。")
            result_model = stats_service.secure_frequency(
                dataset_name=request.dataset_name,
                feature=request.feature,
                party_count=request.party_count,
                seed=request.seed,
                strategy=request.strategy,
            )
        elif request.task_type == "correlation_pearson":
            if not request.feature_x or not request.feature_y:
                raise ValueError("correlation_pearson 任务需要提供 feature_x 和 feature_y。")
            result_model = correlation_service.secure_pearson(
                dataset_name=request.dataset_name,
                feature_x=request.feature_x,
                feature_y=request.feature_y,
                party_count=request.party_count,
                seed=request.seed,
                strategy=request.strategy,
            )
        elif request.task_type == "linear_regression":
            if not request.features:
                raise ValueError("linear_regression 任务需要提供 features。")
            result_model = regression_service.secure_linear_regression(
                dataset_name=request.dataset_name,
                features=request.features,
                target_field=request.target_field,
                party_count=request.party_count,
                seed=request.seed,
                strategy=request.strategy,
                ridge_alpha=request.ridge_alpha,
            )
        elif request.task_type == "logistic_regression":
            if not request.features:
                raise ValueError("logistic_regression 任务需要提供 features。")
            result_model = regression_service.secure_logistic_regression(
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
        else:
            raise ValueError(f"不支持的实验任务类型 {request.task_type}。")

        record = ExperimentRecord(
            experiment_id=f"exp_{uuid4().hex[:12]}",
            created_at=datetime.now().isoformat(timespec="seconds"),
            task_type=request.task_type,
            dataset_name=request.dataset_name,
            party_count=request.party_count,
            strategy=request.strategy,
            partition_preview=partition_preview,
            performance=result_model.performance,
            result=result_model.model_dump(),
        )

        self._conn.execute(
            """INSERT INTO experiments
               (experiment_id, created_at, task_type, dataset_name,
                party_count, strategy, partition_preview, performance, result)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                record.experiment_id,
                record.created_at,
                record.task_type,
                record.dataset_name,
                record.party_count,
                record.strategy,
                json.dumps(record.partition_preview.model_dump(), ensure_ascii=False),
                json.dumps(record.performance.model_dump(), ensure_ascii=False),
                json.dumps(record.result, ensure_ascii=False),
            ),
        )
        self._conn.commit()
        return ExperimentRunResponse(**record.model_dump())

    def list_records(self) -> ExperimentRecordListResponse:
        rows = self._conn.execute(
            "SELECT experiment_id, created_at, task_type, dataset_name, party_count, strategy "
            "FROM experiments ORDER BY created_at DESC"
        ).fetchall()
        return ExperimentRecordListResponse(
            total=len(rows),
            records=[
                ExperimentRecordSummary(
                    experiment_id=row["experiment_id"],
                    created_at=row["created_at"],
                    task_type=row["task_type"],
                    dataset_name=row["dataset_name"],
                    party_count=row["party_count"],
                    strategy=row["strategy"],
                )
                for row in rows
            ],
        )

    def get_record(self, experiment_id: str) -> ExperimentRecord:
        row = self._conn.execute(
            "SELECT * FROM experiments WHERE experiment_id = ?",
            (experiment_id,),
        ).fetchone()
        if row is None:
            raise KeyError(f"未找到实验记录 {experiment_id}。")
        return self._row_to_record(row)


experiment_service = ExperimentService()
