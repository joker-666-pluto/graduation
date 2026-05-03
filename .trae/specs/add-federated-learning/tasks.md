# Tasks

- [ ] Task 1: 扩展数据集注册与加载 — 在 `dataset_service.py` 中新增 California Housing 和 Bike Sharing 数据集
  - [ ] Task 1.1: 在 `DATASET_REGISTRY` 中注册 `california_housing` 数据集定义（scikit-learn `fetch_california_housing`）
  - [ ] Task 1.2: 在 `DATASET_REGISTRY` 中注册 `bike_sharing` 数据集定义（本地 `hour.csv`）
  - [ ] Task 1.3: 实现 `_load_california_housing()` 方法，使用 `fetch_california_housing(as_frame=True)` 加载
  - [ ] Task 1.4: 实现 `_load_bike_sharing()` 方法，从 `DATASET_CACHE_DIR / "hour.csv"` 读取并筛选数值列
  - [ ] Task 1.5: 在 `load_dataframe` 的分发逻辑中添加新数据集分支

- [ ] Task 2: 创建联邦学习 Schema — `backend/app/schemas/federated.py` 和 `backend/app/schemas/fl_experiment.py`
  - [ ] Task 2.1: 定义 `FederatedTrainRequest`（数据集名称、特征、参与方数、策略、种子、学习率、轮数、L2 正则、测试集比例）
  - [ ] Task 2.2: 定义 `FederatedTrainResponse`（模型参数对比、测试集指标对比、训练损失曲线、性能指标、分区预览）
  - [ ] Task 2.3: 定义 `FLExperimentRunRequest`、`FLExperimentRecord`、`FLExperimentRecordListResponse` 等实验记录模型

- [ ] Task 3: 实现联邦学习核心服务 — `backend/app/services/federated_service.py`
  - [ ] Task 3.1: 实现数据预处理（8:2 拆分、特征标准化、设计矩阵构建）
  - [ ] Task 3.2: 实现 FedAvg 训练循环（本地梯度计算 → CKKS 加密 → 密文聚合 → 解密更新）
  - [ ] Task 3.3: 实现集中式明文对照训练
  - [ ] Task 3.4: 实现测试集评估（MSE、RMSE、MAE、R²）
  - [ ] Task 3.5: 实现训练损失曲线记录（每轮训练集 MSE）
  - [ ] Task 3.6: 实现性能计时（本地计算、加密、聚合、解密各阶段）

- [ ] Task 4: 实现联邦学习实验记录服务 — `backend/app/services/fl_experiment_service.py`
  - [ ] Task 4.1: 创建 SQLite 表 `fl_experiments`
  - [ ] Task 4.2: 实现 `run()` 方法（调用 federated_service 并持久化结果）
  - [ ] Task 4.3: 实现 `list_records()` 和 `get_record()` 查询方法

- [ ] Task 5: 创建 API 路由 — `backend/app/api/federated.py`
  - [ ] Task 5.1: `POST /federated/train` — 联邦学习训练接口
  - [ ] Task 5.2: `POST /federated/experiments/run` — 运行实验并保存
  - [ ] Task 5.3: `GET /federated/experiments/records` — 实验记录列表
  - [ ] Task 5.4: `GET /federated/experiments/records/{experiment_id}` — 实验记录详情

- [ ] Task 6: 注册路由 — 在 `main.py` 中引入模块二路由并挂载到 `/module2` 前缀

- [ ] Task 7: 验证与测试
  - [ ] Task 7.1: 启动后端服务，确认 `/module2/federated/train` 在两个数据集上均可正常返回
  - [ ] Task 7.2: 验证实验记录的保存和查询功能

# Task Dependencies
- [Task 2] depends on [Task 1]（Schema 需要知道数据集名称等定义）
- [Task 3] depends on [Task 1]（服务需要加载新数据集）
- [Task 4] depends on [Task 2, Task 3]（实验服务依赖 Schema 和训练服务）
- [Task 5] depends on [Task 2, Task 3, Task 4]（API 路由依赖 Schema 和服务）
- [Task 6] depends on [Task 5]（注册路由依赖路由定义完成）
- [Task 7] depends on [Task 6]（验证依赖所有代码完成）
