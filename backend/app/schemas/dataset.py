from typing import Literal

from pydantic import BaseModel, Field


PartitionStrategy = Literal["iid", "non_iid"]


class DatasetSummary(BaseModel):
    name: str
    scenario: str
    description: str
    label_field: str
    supported_tasks: list[str]


class DatasetListResponse(BaseModel):
    datasets: list[DatasetSummary]


class DatasetInfoResponse(DatasetSummary):
    total_rows: int
    numeric_fields: list[str]
    preview_rows: list[dict[str, float | int | str]]


class PartitionRequest(BaseModel):
    dataset_name: str = Field(description="数据集名称")
    party_count: int = Field(default=3, ge=2, le=10, description="参与方数量")
    seed: int = Field(default=42, description="随机种子")
    strategy: PartitionStrategy = Field(default="iid", description="切分策略：iid 或 non_iid")


class PartyPartition(BaseModel):
    party_id: str
    sample_count: int
    label_min: float | int | str | None = None
    label_max: float | int | str | None = None


class PartitionResponse(BaseModel):
    dataset_name: str
    label_field: str
    total_rows: int
    party_count: int
    seed: int
    strategy: PartitionStrategy
    parties: list[PartyPartition]
