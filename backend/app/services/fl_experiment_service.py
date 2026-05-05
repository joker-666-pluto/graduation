from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from app.schemas.fl_experiment import (
    FLExperimentRecord,
    FLExperimentRecordListResponse,
    FLExperimentRecordSummary,
    FLExperimentRunRequest,
)
from app.services.dataset_service import dataset_service
from app.services.federated_service import federated_service

_DB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "fl_experiments.db"

_CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS fl_experiments (
    experiment_id    TEXT PRIMARY KEY,
    created_at       TEXT NOT NULL,
    dataset_name     TEXT NOT NULL,
    target_field     TEXT NOT NULL,
    features         TEXT NOT NULL,
    party_count      INTEGER NOT NULL,
    strategy         TEXT NOT NULL,
    learning_rate    REAL NOT NULL,
    rounds           INTEGER NOT NULL,
    train_rows       INTEGER NOT NULL,
    test_rows        INTEGER NOT NULL,
    partition_preview TEXT NOT NULL,
    performance      TEXT NOT NULL,
    result           TEXT NOT NULL
);
"""


class FLExperimentService:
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

    def _row_to_record(self, row: sqlite3.Row) -> FLExperimentRecord:
        return FLExperimentRecord(
            experiment_id=row["experiment_id"],
            created_at=row["created_at"],
            dataset_name=row["dataset_name"],
            target_field=row["target_field"],
            features=json.loads(row["features"]),
            party_count=row["party_count"],
            strategy=row["strategy"],
            learning_rate=row["learning_rate"],
            rounds=row["rounds"],
            train_rows=row["train_rows"],
            test_rows=row["test_rows"],
            partition_preview=json.loads(row["partition_preview"]),
            performance=json.loads(row["performance"]),
            result=json.loads(row["result"]),
        )

    def run(self, request: FLExperimentRunRequest):
        from app.schemas.federated import FederatedTrainRequest

        features = request.features
        if not features:
            info = dataset_service.get_dataset_info(request.dataset_name)
            label_field = info.label_field
            numeric_pool = [f for f in info.numeric_fields if f != label_field]
            features = numeric_pool[:6]

        train_request = FederatedTrainRequest(
            dataset_name=request.dataset_name,
            features=features,
            target_field=request.target_field,
            party_count=request.party_count,
            seed=request.seed,
            strategy=request.strategy,
            learning_rate=request.learning_rate,
            rounds=request.rounds,
            local_epochs=request.local_epochs,
            l2_lambda=request.l2_lambda,
            test_ratio=request.test_ratio,
        )

        result_model = federated_service.train(train_request)

        record = FLExperimentRecord(
            experiment_id=f"fl_{uuid4().hex[:12]}",
            created_at=datetime.now().isoformat(timespec="seconds"),
            dataset_name=result_model.dataset_name,
            target_field=result_model.target_field,
            features=result_model.features,
            party_count=result_model.party_count,
            strategy=result_model.strategy,
            learning_rate=result_model.learning_rate,
            rounds=result_model.rounds,
            train_rows=result_model.train_rows,
            test_rows=result_model.test_rows,
            partition_preview=result_model.partition_preview,
            performance=result_model.performance,
            result=result_model.model_dump(),
        )

        self._conn.execute(
            """INSERT INTO fl_experiments
               (experiment_id, created_at, dataset_name, target_field, features,
                party_count, strategy, learning_rate, rounds, train_rows, test_rows,
                partition_preview, performance, result)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                record.experiment_id,
                record.created_at,
                record.dataset_name,
                record.target_field,
                json.dumps(record.features, ensure_ascii=False),
                record.party_count,
                record.strategy,
                record.learning_rate,
                record.rounds,
                record.train_rows,
                record.test_rows,
                json.dumps(record.partition_preview.model_dump(), ensure_ascii=False),
                json.dumps(record.performance.model_dump(), ensure_ascii=False),
                json.dumps(record.result, ensure_ascii=False),
            ),
        )
        self._conn.commit()
        return record

    def list_records(self) -> FLExperimentRecordListResponse:
        rows = self._conn.execute(
            "SELECT experiment_id, created_at, dataset_name, party_count, strategy, rounds "
            "FROM fl_experiments ORDER BY created_at DESC",
        ).fetchall()
        return FLExperimentRecordListResponse(
            total=len(rows),
            records=[
                FLExperimentRecordSummary(
                    experiment_id=row["experiment_id"],
                    created_at=row["created_at"],
                    dataset_name=row["dataset_name"],
                    party_count=row["party_count"],
                    strategy=row["strategy"],
                    rounds=row["rounds"],
                )
                for row in rows
            ],
        )

    def get_record(self, experiment_id: str) -> FLExperimentRecord:
        row = self._conn.execute(
            "SELECT * FROM fl_experiments WHERE experiment_id = ?",
            (experiment_id,),
        ).fetchone()
        if row is None:
            raise KeyError(f"未找到联邦学习实验记录 {experiment_id}。")
        return self._row_to_record(row)


fl_experiment_service = FLExperimentService()
