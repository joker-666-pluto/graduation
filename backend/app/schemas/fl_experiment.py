from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from app.schemas.dataset import PartitionResponse, PartitionStrategy
from app.schemas.federated import FLPerformanceMetrics


class FLExperimentRunRequest(BaseModel):
    dataset_name: str = Field(description="数据集名称")
    features: list[str] | None = Field(default=None, description="建模特征列表")
    target_field: str | None = Field(default=None, description="回归目标字段")
    party_count: int = Field(default=3, ge=2, le=10, description="参与方数量")
    seed: int = Field(default=42, description="随机种子")
    strategy: PartitionStrategy = Field(default="iid", description="切分策略")
    learning_rate: float = Field(default=0.01, gt=0.0, le=5.0, description="学习率")
    rounds: int = Field(default=10, ge=1, le=200, description="联邦训练轮数")
    local_epochs: int = Field(default=1, ge=1, le=50, description="每轮本地训练轮数")
    l2_lambda: float = Field(default=0.0, ge=0.0, description="L2 正则化系数")
    test_ratio: float = Field(default=0.2, gt=0.0, lt=1.0, description="测试集比例")


class FLExperimentRecord(BaseModel):
    experiment_id: str
    created_at: str
    dataset_name: str
    target_field: str
    features: list[str]
    party_count: int
    strategy: PartitionStrategy
    learning_rate: float
    rounds: int
    train_rows: int
    test_rows: int
    partition_preview: PartitionResponse
    performance: FLPerformanceMetrics
    result: dict[str, Any]


class FLExperimentRecordSummary(BaseModel):
    experiment_id: str
    created_at: str
    dataset_name: str
    party_count: int
    strategy: PartitionStrategy
    rounds: int


class FLExperimentRecordListResponse(BaseModel):
    total: int
    records: list[FLExperimentRecordSummary]
