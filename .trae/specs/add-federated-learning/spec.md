# 模块二：联邦学习（FedAvg + CKKS 加密梯度聚合）Spec

## Why

模块一已完成无泄漏联合统计和回归分析，但尚未涉及真正意义上的联邦学习训练流程。模块二引入 FedAvg 联邦学习框架，使用 CKKS 同态加密保护各参与方的梯度上传过程，在加州房价和共享单车两个回归数据集上展示完整的"数据不动模型动"的无泄漏联合计算能力，并通过 8:2 训练/测试集拆分验证模型效果。

## What Changes

- 在 `dataset_service.py` 中新增两个数据集定义和加载逻辑：California Housing（scikit-learn 内置）和 Bike Sharing（本地 CSV `hour.csv`）
- 新建 `backend/app/services/federated_service.py`：实现基于 CKKS 加密梯度的 FedAvg 联邦学习训练流程
- 新建 `backend/app/schemas/federated.py`：定义模块二的请求/响应 Pydantic 模型
- 新建 `backend/app/api/federated.py`：定义模块二的 API 路由
- 在 `main.py` 中注册模块二路由，前缀为 `/module2`
- 新建 `backend/app/services/fl_experiment_service.py`：联邦学习实验记录存储（SQLite）
- 新建 `backend/app/schemas/fl_experiment.py`：联邦学习实验记录的请求/响应模型

## Impact

- Affected code:
  - `backend/app/services/dataset_service.py` — 新增数据集注册和加载
  - `backend/app/main.py` — 注册 `/module2` 路由
  - `backend/app/services/he_service.py` — 可能需要更大参数以支持较长向量（视情况调整）
- New files:
  - `backend/app/services/federated_service.py`
  - `backend/app/services/fl_experiment_service.py`
  - `backend/app/schemas/federated.py`
  - `backend/app/schemas/fl_experiment.py`
  - `backend/app/api/federated.py`

## ADDED Requirements

### Requirement: 数据集扩展

系统 SHALL 支持两个新的回归数据集：

- **California Housing**：通过 `sklearn.datasets.fetch_california_housing` 加载，场景描述为"多区域联合房价预测"，标签字段为 `median_house_value`
- **Bike Sharing**：从本地 `backend/data/datasets/hour.csv` 加载，场景描述为"多城市联合出行量预测"，标签字段为 `cnt`（总租车数），数据集需要选取数值型特征列用于建模

#### Scenario: 加载加州房价数据集

- **WHEN** 调用 `dataset_service.load_dataframe("california_housing")`
- **THEN** 返回包含 `median_house_value` 标签列和所有数值特征的 DataFrame

#### Scenario: 加载共享单车数据集

- **WHEN** 调用 `dataset_service.load_dataframe("bike_sharing")`
- **THEN** 返回从 `hour.csv` 读取的 DataFrame，仅保留数值型建模特征列（`temp, atemp, hum, windspeed, season, yr, mnth, hr, holiday, weekday, workingday, weathersit`）和标签列 `cnt`

### Requirement: 训练/测试集拆分

系统 SHALL 在联邦学习训练前将数据集按 8:2 比例拆分为训练集和测试集。

- 拆分 SHALL 使用可配置的随机种子 `seed` 保证可复现
- 训练集用于各参与方本地训练
- 测试集仅用于最终模型评估，不参与训练

#### Scenario: 默认 8:2 拆分

- **WHEN** 用户发起联邦学习训练请求，未指定拆分比例
- **THEN** 系统默认使用 80% 训练集、20% 测试集

### Requirement: FedAvg 联邦学习训练

系统 SHALL 实现基于 CKKS 加密梯度聚合的 FedAvg 联邦学习回归训练：

1. 将训练数据按配置的参与方数量和切分策略（IID / Non-IID）进行分区
2. 初始化全局模型参数（线性回归：权重 + 偏置）
3. 每轮（round）：
   - 各参与方本地计算梯度（基于当前全局模型）
   - 各参与方使用 CKKS 加密梯度向量
   - 服务端对密文梯度执行 FedAvg 聚合（加权平均）
   - 解密聚合梯度，更新全局模型
4. 重复至指定轮数
5. 使用测试集评估最终模型

#### Scenario: IID 切分训练

- **WHEN** 用户选择 IID 切分策略并启动训练
- **THEN** 各参与方获得均匀分布的训练数据分片，每轮上传加密梯度

#### Scenario: Non-IID 切分训练

- **WHEN** 用户选择 Non-IID 切分策略并启动训练
- **THEN** 各参与方按标签值排序分区，模拟数据异构场景

### Requirement: CKKS 加密梯度聚合

系统 SHALL 使用 TenSEAL CKKS 同态加密对各参与方的梯度向量进行加密，服务端仅对密文执行加法聚合（FedAvg 加权平均），不接触明文梯度。

- 加密对象：每个参与方每轮的梯度向量（权重梯度 + 偏置梯度）
- 聚合方式：密文加法 + 解密后除以总样本数（FedAvg 加权平均）
- 性能指标 SHALL 记录：本地计算、加密、聚合、解密各阶段耗时

#### Scenario: 加密梯度聚合正确性

- **WHEN** 完成 FedAvg 训练
- **THEN** 加密聚合后的全局模型参数与明文集中式训练结果一致（误差在 CKKS 精度范围内）

### Requirement: 模型评估

系统 SHALL 在训练完成后使用测试集对联邦模型进行评估，输出以下回归指标：

- MSE（均方误差）
- RMSE（均方根误差）
- MAE（平均绝对误差）
- R²（决定系数）

同时 SHALL 提供集中式明文训练的对照结果，便于对比。

#### Scenario: 联邦模型 vs 集中式模型对比

- **WHEN** 训练完成
- **THEN** 返回联邦模型和集中式模型在测试集上的 MSE、RMSE、MAE、R² 指标对比

### Requirement: 联邦学习 API 接口

系统 SHALL 提供以下 `/module2` 前缀的 API 接口：

1. **`POST /module2/federated/train`** — 启动联邦学习训练
   - 请求参数：数据集名称、特征列表、参与方数量、切分策略、随机种子、学习率、训练轮数、正则化系数、测试集比例
   - 响应：全局模型参数、联邦/集中式测试集指标对比、训练损失曲线数据、性能指标

2. **`POST /module2/federated/experiments/run`** — 运行实验并保存记录（复用训练逻辑）

3. **`GET /module2/federated/experiments/records`** — 获取实验记录列表

4. **`GET /module2/federated/experiments/records/{experiment_id}`** — 获取单条实验记录详情

#### Scenario: 启动联邦学习训练

- **WHEN** 前端发送 `POST /module2/federated/train` 请求
- **THEN** 后端执行完整的 FedAvg 训练流程并返回模型结果和性能数据

### Requirement: 联邦学习实验记录

系统 SHALL 将联邦学习实验结果持久化到 SQLite 数据库，包含：

- 实验元数据（ID、创建时间、任务类型、数据集、参与方数、策略等）
- 模型参数（联邦 vs 集中式）
- 测试集评估指标
- 训练损失曲线
- 性能指标
- 数据分区预览

#### Scenario: 查看历史实验

- **WHEN** 用户请求实验记录列表
- **THEN** 返回所有联邦学习实验的摘要信息，按时间倒序排列

### Requirement: 训练损失曲线

系统 SHALL 在每轮训练中记录全局模型在训练集上的平均损失值，作为训练损失曲线数据返回给前端。

#### Scenario: 损失曲线数据返回

- **WHEN** 训练完成
- **THEN** 响应中包含 `round_losses` 列表，长度等于训练轮数，每个元素为该轮的平均 MSE 损失
