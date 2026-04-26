from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

from app.schemas.dataset import PartitionResponse, PartitionStrategy


ExperimentTaskType = Literal[
    "stats_mean",
    "stats_variance",
    "stats_frequency",
    "correlation_pearson",
    "linear_regression",
    "logistic_regression",
]


class PerformanceMetrics(BaseModel):
    secure_total_ms: float
    plain_total_ms: float
    local_compute_total_ms: float
    encryption_total_ms: float
    aggregation_total_ms: float
    decryption_total_ms: float


class StatsRequest(BaseModel):
    dataset_name: str = Field(description="数据集名称")
    features: list[str] = Field(min_length=1, description="数值特征列表")
    party_count: int = Field(default=3, ge=2, le=10, description="参与方数量")
    seed: int = Field(default=42, description="随机种子")
    strategy: PartitionStrategy = Field(default="iid", description="切分策略：iid 或 non_iid")


class FeatureComparison(BaseModel):
    secure_value: float
    plain_value: float
    absolute_error: float


class StatsResponse(BaseModel):
    dataset_name: str
    metric: str
    party_count: int
    strategy: PartitionStrategy
    features: dict[str, FeatureComparison]
    performance: PerformanceMetrics


class FrequencyRequest(BaseModel):
    dataset_name: str = Field(description="数据集名称")
    feature: str = Field(description="频数统计字段")
    party_count: int = Field(default=3, ge=2, le=10, description="参与方数量")
    seed: int = Field(default=42, description="随机种子")
    strategy: PartitionStrategy = Field(default="iid", description="切分策略：iid 或 non_iid")


class FrequencyBucket(BaseModel):
    secure_count: int
    plain_count: int
    absolute_error: int


class FrequencyResponse(BaseModel):
    dataset_name: str
    metric: str
    feature: str
    party_count: int
    strategy: PartitionStrategy
    buckets: dict[str, FrequencyBucket]
    performance: PerformanceMetrics


class CorrelationRequest(BaseModel):
    dataset_name: str = Field(description="数据集名称")
    feature_x: str = Field(description="特征 X")
    feature_y: str = Field(description="特征 Y")
    party_count: int = Field(default=3, ge=2, le=10, description="参与方数量")
    seed: int = Field(default=42, description="随机种子")
    strategy: PartitionStrategy = Field(default="iid", description="切分策略：iid 或 non_iid")


class CorrelationResponse(BaseModel):
    dataset_name: str
    metric: str
    feature_x: str
    feature_y: str
    party_count: int
    strategy: PartitionStrategy
    secure_value: float
    plain_value: float
    absolute_error: float
    performance: PerformanceMetrics


class LinearRegressionRequest(BaseModel):
    dataset_name: str = Field(description="数据集名称")
    features: list[str] = Field(min_length=1, description="建模特征列表")
    target_field: str | None = Field(default=None, description="回归目标字段，默认为数据集标签字段")
    party_count: int = Field(default=3, ge=2, le=10, description="参与方数量")
    seed: int = Field(default=42, description="随机种子")
    strategy: PartitionStrategy = Field(default="iid", description="切分策略：iid 或 non_iid")
    ridge_alpha: float = Field(default=1e-6, ge=0.0, description="数值稳定项")


class LogisticRegressionRequest(BaseModel):
    dataset_name: str = Field(description="数据集名称")
    features: list[str] = Field(min_length=1, description="建模特征列表")
    target_field: str | None = Field(default=None, description="二分类目标字段，默认为数据集标签字段")
    party_count: int = Field(default=3, ge=2, le=10, description="参与方数量")
    seed: int = Field(default=42, description="随机种子")
    strategy: PartitionStrategy = Field(default="iid", description="切分策略：iid 或 non_iid")
    learning_rate: float = Field(default=0.3, gt=0.0, le=5.0, description="梯度下降学习率")
    epochs: int = Field(default=120, ge=10, le=2000, description="训练轮数")
    l2_lambda: float = Field(default=0.0, ge=0.0, description="L2 正则化系数")


class LinearRegressionResponse(BaseModel):
    dataset_name: str
    target_field: str
    features: list[str]
    party_count: int
    strategy: PartitionStrategy
    intercept: FeatureComparison
    coefficients: dict[str, FeatureComparison]
    metrics: dict[str, FeatureComparison]
    performance: PerformanceMetrics


class LogisticRegressionResponse(BaseModel):
    dataset_name: str
    target_field: str
    features: list[str]
    party_count: int
    strategy: PartitionStrategy
    learning_rate: float
    epochs: int
    intercept: FeatureComparison
    coefficients: dict[str, FeatureComparison]
    metrics: dict[str, FeatureComparison]
    performance: PerformanceMetrics


class ExperimentRunRequest(BaseModel):
    task_type: ExperimentTaskType = Field(description="实验任务类型")
    dataset_name: str = Field(description="数据集名称")
    features: list[str] | None = Field(default=None, description="需要使用的特征列表")
    feature: str | None = Field(default=None, description="频数统计字段")
    feature_x: str | None = Field(default=None, description="相关性分析特征 X")
    feature_y: str | None = Field(default=None, description="相关性分析特征 Y")
    target_field: str | None = Field(default=None, description="建模目标字段")
    party_count: int = Field(default=3, ge=2, le=10, description="参与方数量")
    seed: int = Field(default=42, description="随机种子")
    strategy: PartitionStrategy = Field(default="iid", description="切分策略：iid 或 non_iid")
    ridge_alpha: float = Field(default=1e-6, ge=0.0, description="线性回归数值稳定项")
    learning_rate: float = Field(default=0.3, gt=0.0, le=5.0, description="逻辑回归学习率")
    epochs: int = Field(default=120, ge=10, le=2000, description="逻辑回归训练轮数")
    l2_lambda: float = Field(default=0.0, ge=0.0, description="逻辑回归 L2 正则化系数")


class ExperimentRecord(BaseModel):
    experiment_id: str
    created_at: str
    task_type: ExperimentTaskType
    dataset_name: str
    party_count: int
    strategy: PartitionStrategy
    partition_preview: PartitionResponse
    performance: PerformanceMetrics
    result: dict[str, Any]


class ExperimentRunResponse(ExperimentRecord):
    pass


class ExperimentRecordSummary(BaseModel):
    experiment_id: str
    created_at: str
    task_type: ExperimentTaskType
    dataset_name: str
    party_count: int
    strategy: PartitionStrategy


class ExperimentRecordListResponse(BaseModel):
    total: int
    records: list[ExperimentRecordSummary]
