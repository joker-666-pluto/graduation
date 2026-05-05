from __future__ import annotations

import random
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import pandas as pd
from sklearn.datasets import fetch_california_housing, load_breast_cancer, load_diabetes

from app.schemas.dataset import DatasetInfoResponse, DatasetSummary, PartitionResponse, PartyPartition, PartitionStrategy


BASE_DIR = Path(__file__).resolve().parents[2]
DATASET_CACHE_DIR = BASE_DIR / "data" / "datasets"
DATASET_CACHE_DIR.mkdir(parents=True, exist_ok=True)
ADULT_DATA_FILE = DATASET_CACHE_DIR / "adult.data"


@dataclass(frozen=True)
class DatasetDefinition:
    name: str
    scenario: str
    description: str
    label_field: str
    supported_tasks: tuple[str, ...]


DATASET_REGISTRY = {
    "diabetes": DatasetDefinition(
        name="diabetes",
        scenario="多医院联合疾病统计",
        description="scikit-learn 内置糖尿病真实数据集，适合做多医院联合指标分析与回归前验证。",
        label_field="disease_progression",
        supported_tasks=("联合统计", "相关性分析", "回归前验证"),
    ),
    "adult_income": DatasetDefinition(
        name="adult_income",
        scenario="多银行联合风险分析 / 多企业联合市场分析",
        description="UCI Adult 真实数据集，适合模拟收入分层、用户画像与风险分析。",
        label_field="income_label",
        supported_tasks=("联合统计", "相关性分析", "收入预测预处理"),
    ),
    "breast_cancer": DatasetDefinition(
        name="breast_cancer",
        scenario="多医院联合疾病统计",
        description="scikit-learn 内置乳腺癌真实数据集，适合快速验证安全联合分析链路。",
        label_field="target",
        supported_tasks=("联合统计", "相关性分析", "逻辑回归前验证"),
    ),
    "california_housing": DatasetDefinition(
        name="california_housing",
        scenario="多区域联合房价预测",
        description="scikit-learn 内置加州房价真实数据集，适合模拟多区域联邦学习回归预测。",
        label_field="median_house_value",
        supported_tasks=("联邦学习",),
    ),
    "bike_sharing": DatasetDefinition(
        name="bike_sharing",
        scenario="多城市联合出行量预测",
        description="UCI Bike Sharing 真实数据集，适合模拟多城市联邦学习回归预测。",
        label_field="cnt",
        supported_tasks=("联邦学习",),
    ),
}


class DatasetService:
    def get_label_field(self, dataset_name: str) -> str:
        return self._get_definition(dataset_name).label_field

    def list_datasets(self) -> list[DatasetSummary]:
        return [
            DatasetSummary(
                name=definition.name,
                scenario=definition.scenario,
                description=definition.description,
                label_field=definition.label_field,
                supported_tasks=list(definition.supported_tasks),
            )
            for definition in DATASET_REGISTRY.values()
        ]

    def get_dataset_info(self, dataset_name: str) -> DatasetInfoResponse:
        definition = self._get_definition(dataset_name)
        rows = self.load_rows(dataset_name)
        numeric_fields = [
            field_name
            for field_name, value in rows[0].items()
            if isinstance(value, (int, float))
        ] if rows else []
        preview_rows = rows[:5]
        return DatasetInfoResponse(
            name=definition.name,
            scenario=definition.scenario,
            description=definition.description,
            label_field=definition.label_field,
            supported_tasks=list(definition.supported_tasks),
            total_rows=len(rows),
            numeric_fields=numeric_fields,
            preview_rows=preview_rows,
        )

    def partition_preview(
        self,
        dataset_name: str,
        party_count: int,
        seed: int,
        strategy: PartitionStrategy,
    ) -> PartitionResponse:
        definition = self._get_definition(dataset_name)
        partitions = self.partition_rows(dataset_name, party_count, seed, strategy)
        return PartitionResponse(
            dataset_name=dataset_name,
            label_field=definition.label_field,
            total_rows=sum(len(partition) for partition in partitions),
            party_count=party_count,
            seed=seed,
            strategy=strategy,
            parties=[
                PartyPartition(
                    party_id=f"party_{index + 1}",
                    sample_count=len(partition),
                    label_min=self._partition_label_boundary(partition, definition.label_field, "min"),
                    label_max=self._partition_label_boundary(partition, definition.label_field, "max"),
                )
                for index, partition in enumerate(partitions)
            ],
        )

    def load_rows(self, dataset_name: str) -> list[dict[str, float | int | str]]:
        data_frame = self.load_dataframe(dataset_name)
        records = data_frame.to_dict(orient="records")
        return [self._normalize_record(record) for record in records]

    @lru_cache(maxsize=8)
    def load_dataframe(self, dataset_name: str) -> pd.DataFrame:
        self._get_definition(dataset_name)
        if dataset_name == "diabetes":
            return self._load_diabetes()
        if dataset_name == "adult_income":
            return self._load_adult_income()
        if dataset_name == "breast_cancer":
            return self._load_breast_cancer()
        if dataset_name == "california_housing":
            return self._load_california_housing()
        if dataset_name == "bike_sharing":
            return self._load_bike_sharing()
        raise KeyError(f"未找到数据集 {dataset_name}。")

    def partition_rows(
        self,
        dataset_name: str,
        party_count: int,
        seed: int,
        strategy: PartitionStrategy = "iid",
    ) -> list[list[dict[str, float | int | str]]]:
        if party_count < 2:
            raise ValueError("参与方数量至少为 2。")

        rows = self.load_rows(dataset_name)
        if party_count > len(rows):
            raise ValueError("参与方数量不能超过样本数。")
        definition = self._get_definition(dataset_name)
        self._validate_partition_strategy(strategy)

        if strategy == "iid":
            shuffled_rows = rows[:]
            random.Random(seed).shuffle(shuffled_rows)
            partitions = [[] for _ in range(party_count)]
            for index, row in enumerate(shuffled_rows):
                partitions[index % party_count].append(row)
            return partitions

        shuffled_rows = rows[:]
        random.Random(seed).shuffle(shuffled_rows)
        sorted_rows = sorted(
            shuffled_rows,
            key=lambda row: self._partition_sort_key(row.get(definition.label_field, "")),
        )
        base_size, remainder = divmod(len(sorted_rows), party_count)
        partitions: list[list[dict[str, float | int | str]]] = []
        start_index = 0
        for index in range(party_count):
            size = base_size + (1 if index < remainder else 0)
            partitions.append(sorted_rows[start_index:start_index + size])
            start_index += size
        return partitions

    def validate_numeric_features(self, dataset_name: str, features: list[str]) -> None:
        rows = self.load_rows(dataset_name)
        if not rows:
            raise ValueError("数据集为空。")
        available_fields = set(rows[0].keys())
        for feature in features:
            if feature not in available_fields:
                raise ValueError(f"字段 {feature} 不存在于数据集 {dataset_name} 中。")
            sample = rows[0][feature]
            if not isinstance(sample, (int, float)):
                raise ValueError(f"字段 {feature} 不是数值型字段。")

    def get_modeling_frame(
        self,
        dataset_name: str,
        features: list[str],
        target_field: str | None = None,
    ) -> tuple[pd.DataFrame, str]:
        if not features:
            raise ValueError("建模特征不能为空。")
        self.validate_numeric_features(dataset_name, features)
        resolved_target_field = target_field or self.get_label_field(dataset_name)
        data_frame = self.load_dataframe(dataset_name).copy()
        if resolved_target_field not in data_frame.columns:
            raise ValueError(f"字段 {resolved_target_field} 不存在于数据集 {dataset_name} 中。")
        modeling_frame = data_frame[features + [resolved_target_field]].copy()
        if modeling_frame[resolved_target_field].isnull().any():
            raise ValueError(f"目标字段 {resolved_target_field} 存在缺失值，无法建模。")
        return modeling_frame, resolved_target_field

    def validate_binary_target(
        self,
        dataset_name: str,
        target_field: str | None = None,
    ) -> str:
        resolved_target_field = target_field or self.get_label_field(dataset_name)
        data_frame = self.load_dataframe(dataset_name).copy()
        if resolved_target_field not in data_frame.columns:
            raise ValueError(f"字段 {resolved_target_field} 不存在于数据集 {dataset_name} 中。")
        unique_values = sorted({int(value) for value in data_frame[resolved_target_field].tolist()})
        if unique_values != [0, 1]:
            raise ValueError(
                f"字段 {resolved_target_field} 不是二分类标签，当前唯一值为 {unique_values}。"
            )
        return resolved_target_field

    def _get_definition(self, dataset_name: str) -> DatasetDefinition:
        if dataset_name not in DATASET_REGISTRY:
            raise KeyError(f"未找到数据集 {dataset_name}。")
        return DATASET_REGISTRY[dataset_name]

    @staticmethod
    def _validate_partition_strategy(strategy: PartitionStrategy) -> None:
        if strategy not in {"iid", "non_iid"}:
            raise ValueError(f"不支持的切分策略 {strategy}。")

    @staticmethod
    def _partition_sort_key(value: float | int | str) -> tuple[int, float | str]:
        if isinstance(value, (int, float)):
            return (0, float(value))
        return (1, str(value))

    @classmethod
    def _partition_label_boundary(
        cls,
        partition: list[dict[str, float | int | str]],
        label_field: str,
        boundary: str,
    ) -> float | int | str | None:
        if not partition:
            return None
        labels = [row[label_field] for row in partition]
        sorted_labels = sorted(labels, key=cls._partition_sort_key)
        if boundary == "min":
            return sorted_labels[0]
        return sorted_labels[-1]

    @staticmethod
    def _normalize_record(record: dict[str, object]) -> dict[str, float | int | str]:
        normalized: dict[str, float | int | str] = {}
        for key, value in record.items():
            if isinstance(value, bool):
                normalized[key] = int(value)
            elif isinstance(value, int):
                normalized[key] = value
            elif isinstance(value, float):
                normalized[key] = round(value, 6)
            elif value is None:
                normalized[key] = ""
            else:
                normalized[key] = str(value)
        return normalized

    @staticmethod
    def _sanitize_columns(columns: list[str]) -> list[str]:
        sanitized = []
        for column in columns:
            renamed = column.strip().lower()
            renamed = renamed.replace(" ", "_")
            renamed = renamed.replace("-", "_")
            renamed = renamed.replace("(", "")
            renamed = renamed.replace(")", "")
            renamed = renamed.replace("/", "_")
            sanitized.append(renamed)
        return sanitized

    def _load_diabetes(self) -> pd.DataFrame:
        bunch = load_diabetes(as_frame=True, scaled=False)
        data_frame = bunch.frame.copy()
        data_frame.columns = self._sanitize_columns(list(data_frame.columns))
        data_frame.rename(columns={"target": "disease_progression"}, inplace=True)
        return data_frame

    def _load_breast_cancer(self) -> pd.DataFrame:
        bunch = load_breast_cancer(as_frame=True)
        data_frame = bunch.frame.copy()
        data_frame.columns = self._sanitize_columns(list(data_frame.columns))
        return data_frame

    def _load_adult_income(self) -> pd.DataFrame:
        if not ADULT_DATA_FILE.exists():
            raise FileNotFoundError(
                "未找到 UCI Adult 数据集缓存文件 backend/data/datasets/adult.data。"
            )
        column_names = [
            "age",
            "workclass",
            "fnlwgt",
            "education",
            "education_num",
            "marital_status",
            "occupation",
            "relationship",
            "race",
            "sex",
            "capital_gain",
            "capital_loss",
            "hours_per_week",
            "native_country",
            "income_label_raw",
        ]
        data_frame = pd.read_csv(
            ADULT_DATA_FILE,
            header=None,
            names=column_names,
            skipinitialspace=True,
            na_values="?",
        )
        data_frame.columns = self._sanitize_columns(list(data_frame.columns))
        data_frame["income_label"] = (
            data_frame["income_label_raw"].astype(str).str.strip().map({">50K": 1, "<=50K": 0}).fillna(-1).astype(int)
        )
        data_frame.drop(columns=["income_label_raw"], inplace=True)
        data_frame.fillna("unknown", inplace=True)
        return data_frame

    def _load_california_housing(self) -> pd.DataFrame:
        data_home = str(DATASET_CACHE_DIR)
        bunch = fetch_california_housing(as_frame=True, data_home=data_home)
        data_frame = bunch.frame.copy()
        data_frame.columns = self._sanitize_columns(list(data_frame.columns))
        data_frame.rename(columns={"medhouseval": "median_house_value"}, inplace=True)
        return data_frame

    def _load_bike_sharing(self) -> pd.DataFrame:
        csv_path = DATASET_CACHE_DIR / "hour.csv"
        if not csv_path.exists():
            raise FileNotFoundError(
                "未找到 Bike Sharing 数据集缓存文件 backend/data/datasets/hour.csv。"
            )
        data_frame = pd.read_csv(csv_path)
        feature_columns = [
            "season", "yr", "mnth", "hr", "holiday", "weekday",
            "workingday", "weathersit", "temp", "atemp", "hum", "windspeed",
            "casual", "registered", "cnt",
        ]
        available = [col for col in feature_columns if col in data_frame.columns]
        data_frame = data_frame[available].copy()
        return data_frame


dataset_service = DatasetService()
