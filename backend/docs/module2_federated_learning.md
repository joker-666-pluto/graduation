# 模块 2 联邦学习完成情况

## 1. 当前结论

模块 2（联邦学习）后端已完成，当前已具备基于 CKKS 同态加密的 FedAvg 联邦学习回归训练能力。

这一模块采用与模块 1 一致的"单机模拟多参与方"方案，并在此基础上引入了完整的联邦学习训练流程：

- 训练集 / 测试集拆分（默认 8:2）
- 训练数据按参与方分片（IID / Non-IID）
- 各参与方本地梯度计算
- CKKS 同态加密梯度上传
- 服务端密文聚合（FedAvg 加权平均）
- 解密后更新全局模型
- 测试集回归指标评估
- 集中式明文对照实验
- 训练损失曲线记录
- 实验记录持久化

对于毕设演示、论文实验和接口联调来说，这一版本已经可以作为模块 2 的完整后端实现。

## 2. 数据集

### 2.1 新增数据集

模块 2 新增了两个回归数据集，均已在 `dataset_service.py` 中注册，可通过模块一的数据集接口统一访问：

| 数据集名称 | 来源 | 场景描述 | 标签字段 |
|-----------|------|---------|---------|
| `california_housing` | scikit-learn `fetch_california_housing` | 多区域联合房价预测 | `median_house_value` |
| `bike_sharing` | 本地 `backend/data/datasets/hour.csv` | 多城市联合出行量预测 | `cnt` |

### 2.2 California Housing

通过 `sklearn.datasets.fetch_california_housing(as_frame=True)` 加载，共 20640 条样本，包含 8 个数值特征：

- `medinc`（收入中位数）
- `houseage`（房屋年龄中位数）
- `averooms`（平均房间数）
- `avebedrms`（平均卧室数）
- `population`（人口数）
- `aveoccup`（平均入住率）
- `latitude`（纬度）
- `longitude`（经度）

标签字段为 `median_house_value`（房屋价值中位数，单位：十万美元）。

### 2.3 Bike Sharing

从本地 `backend/data/datasets/hour.csv` 加载，共 17379 条小时级共享单车记录，选取的数值型建模特征包括：

- `season`、`yr`、`mnth`、`hr`、`holiday`、`weekday`、`workingday`、`weathersit`
- `temp`（标准化温度）、`atemp`（标准化体感温度）、`hum`（湿度）、`windspeed`（风速）
- `casual`（临时用户数）、`registered`（注册用户数）

标签字段为 `cnt`（总租车数 = casual + registered）。

### 2.4 数据集接口复用

两个新数据集自动出现在模块一的数据集列表接口中：

- `GET /module1/datasets` — 包含全部 5 个数据集
- `GET /module1/datasets/{dataset_name}` — 查看数据集详情与字段预览
- `POST /module1/datasets/partition` — 查看数据分区预览

## 3. FedAvg 联邦学习训练

### 3.1 训练流程

模块 2 实现了完整的 FedAvg 联邦学习训练流程，具体步骤如下：

1. **数据预处理**：对建模数据进行特征标准化（Z-Score），构建增广设计矩阵（含偏置列）
2. **训练 / 测试拆分**：按可配置的 `test_ratio`（默认 0.2）和 `seed` 随机拆分
3. **训练数据分区**：将训练集按参与方数量和切分策略分为多个分片
4. **初始化全局模型**：权重初始化为零向量
5. **每轮训练**（共 `rounds` 轮）：
   - 各参与方使用当前全局模型对本地数据做前向预测
   - 各参与方计算本地梯度向量 `X_local^T @ (y_pred - y_local)`
   - 各参与方使用 CKKS 同态加密对梯度向量和样本数加密
   - 服务端对密文梯度执行加法聚合，同时聚合密文样本数
   - 解密聚合梯度，除以总样本数得到平均梯度（FedAvg）
   - 应用 L2 正则化（偏置项不参与正则化）
   - 使用学习率更新全局模型权重
6. **损失记录**：每轮计算全局模型在训练集上的 MSE 损失
7. **测试集评估**：训练结束后使用测试集评估联邦模型和集中式对照模型

### 3.2 CKKS 加密梯度聚合

加密梯度聚合是模块 2 的核心安全机制：

- **加密对象**：每个参与方每轮的梯度向量（权重梯度 + 偏置梯度）和本地样本数
- **加密方案**：TenSEAL CKKS（与模块 1 一致）
- **聚合方式**：密文向量加法 + 密文数加法
- **FedAvg 实现**：解密后除以总样本数，等价于按样本数加权的梯度平均

安全性保证：

- 服务端在聚合过程中仅接触密文，不接触任何参与方的明文梯度
- 各参与方的梯度在上传前已加密，无法从密文中推断单个参与方的数据信息
- 聚合后统一解密得到全局梯度，与集中式训练的梯度计算结果一致

### 3.3 IID / Non-IID 切分策略

与模块 1 一致，模块 2 支持 IID 和 Non-IID 两种切分策略：

- **IID**：训练数据随机打乱后轮询分配给各参与方，各参与方数据分布近似均匀
- **Non-IID**：训练数据按标签值排序后连续分段，各参与方数据分布存在显著差异，模拟数据异构场景

### 3.4 集中式明文对照

每次联邦训练同时执行一个集中式明文训练作为对照：

- 使用与联邦训练完全相同的训练集、测试集、特征标准化参数
- 使用相同的超参数（学习率、训练轮数、正则化系数）
- 在全量训练集上直接进行梯度下降
- 输出联邦模型 vs 集中式模型的参数和指标对比

由于 CKKS 同态加密的特性（有限精度近似计算），联邦模型与集中式模型之间存在极小的数值误差，但在实际精度范围内可视为一致。

## 4. 模型评估

### 4.1 回归指标

训练完成后，使用测试集对联邦模型和集中式模型分别计算以下回归指标：

| 指标 | 说明 |
|------|------|
| MSE | 均方误差 |
| RMSE | 均方根误差 |
| MAE | 平均绝对误差 |
| R² | 决定系数 |

每个指标均以 `FLFeatureComparison` 格式返回，包含：

- `secure_value`：联邦模型在测试集上的指标值
- `plain_value`：集中式模型在测试集上的指标值
- `absolute_error`：两者之差的绝对值

### 4.2 训练损失曲线

每轮训练结束后记录全局模型在全量训练集上的 MSE 损失值，作为 `round_losses` 列表返回。该数据可用于前端绘制训练损失曲线，直观展示模型收敛过程。

## 5. 实验记录

### 5.1 持久化存储

模块 2 使用独立的 SQLite 数据库 `backend/data/fl_experiments.db` 存储联邦学习实验记录。

每条记录包含：

- 实验元数据：ID、创建时间、数据集名称、标签字段、特征列表
- 训练参数：参与方数量、切分策略、学习率、训练轮数
- 数据规模：训练集行数、测试集行数
- 分区预览：各参与方的样本数和标签分布
- 性能指标：本地计算、加密、聚合、解密各阶段耗时
- 完整结果：模型参数、测试指标、损失曲线等完整快照

### 5.2 自动特征选择

实验接口支持不指定特征列表，此时系统自动选取数据集的前 6 个数值型特征（排除标签字段）用于训练。

## 6. 已开放接口

### 6.1 联邦学习训练接口

- `POST /module2/federated/train` — 启动联邦学习训练

请求参数：

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `dataset_name` | string | 必填 | 数据集名称 |
| `features` | list[str] | 必填 | 建模特征列表 |
| `target_field` | string | null | 回归目标字段，默认为数据集标签字段 |
| `party_count` | int | 3 | 参与方数量（2-10） |
| `seed` | int | 42 | 随机种子 |
| `strategy` | string | "iid" | 切分策略：iid 或 non_iid |
| `learning_rate` | float | 0.01 | 学习率 |
| `rounds` | int | 10 | 联邦训练轮数（1-200） |
| `local_epochs` | int | 1 | 每轮本地训练轮数（1-50） |
| `l2_lambda` | float | 0.0 | L2 正则化系数 |
| `test_ratio` | float | 0.2 | 测试集比例 |

### 6.2 实验记录接口

- `POST /module2/federated/experiments/run` — 运行训练并保存实验记录
- `GET /module2/federated/experiments/records` — 获取实验记录列表
- `GET /module2/federated/experiments/records/{experiment_id}` — 获取单条实验记录详情

## 7. 文件结构

模块 2 新增 / 修改的文件：

```
backend/
├── app/
│   ├── api/
│   │   └── federated.py              # 模块 2 API 路由（/module2 前缀）
│   ├── schemas/
│   │   ├── federated.py              # 联邦学习训练请求/响应模型
│   │   └── fl_experiment.py          # 实验记录请求/响应模型
│   ├── services/
│   │   ├── federated_service.py      # FedAvg + CKKS 核心训练服务
│   │   ├── fl_experiment_service.py  # 实验记录持久化服务
│   │   └── dataset_service.py        # 新增两个数据集（修改）
│   └── main.py                       # 注册 /module2 路由（修改）
├── data/
│   ├── datasets/
│   │   └── hour.csv                  # Bike Sharing 数据集
│   └── fl_experiments.db             # 联邦学习实验记录数据库
```

## 8. 技术路线

当前模块 2 的技术路线如下：

- 后端框架：FastAPI
- 环境管理：uv
- 同态方案：TenSEAL CKKS（与模块 1 共享 `he_service`）
- 联邦学习：FedAvg（梯度平均）
- 数据集来源：scikit-learn California Housing + UCI Bike Sharing
- 计算方式：单机模拟多参与方
- 训练方式：线性回归梯度下降 + CKKS 加密梯度聚合
- 评估方式：测试集 MSE / RMSE / MAE / R² + 集中式对照
- 实验能力：实验记录 + 性能评估 + 损失曲线

## 9. 适合的演示场景

当前最适合的演示场景包括：

- `california_housing`
  - 多区域联合房价预测
  - 演示 FedAvg 在不同切分策略下的收敛行为
  - 展示 CKKS 加密梯度聚合的无泄漏计算
- `bike_sharing`
  - 多城市联合出行量预测
  - 演示大规模数据集上的联邦学习训练
  - 展示训练损失曲线的收敛过程

## 10. 当前边界

当前版本已满足模块 2 的核心目标，但仍有以下边界：

- 不是实际分布式部署，采用单机模拟多参与方
- 仅支持线性回归模型，未实现深度神经网络联邦学习
- 未实现差分隐私等额外隐私增强机制
- 未实现客户端选择、异步聚合等高级 FedAvg 变体
- `local_epochs` 参数已预留但当前实现中每轮仅执行一次本地前向/反向传播

这些内容如果后续需要，可以作为论文扩展工作或下一阶段迭代处理。

## 11. 启动方式

在 `backend/` 目录下运行：

```bash
uv run uvicorn app.main:app --reload
```

启动后可通过 `/docs` 直接查看并测试全部接口（模块 1 和模块 2 统一在一个 FastAPI 应用中）。

## 12. 验证情况

当前已通过接口测试验证：

- California Housing 数据集加载正常（20640 行，标签字段 `median_house_value`）
- Bike Sharing 数据集加载正常（17379 行，标签字段 `cnt`）
- 两个数据集均出现在 `GET /module1/datasets` 列表中
- `POST /module2/federated/train` 在 California Housing 上训练正常（16512 训练 + 4128 测试）
- `POST /module2/federated/train` 在 Bike Sharing 上训练正常（13904 训练 + 3475 测试）
- 联邦模型与集中式模型测试集指标完全一致（CKKS 精度范围内）
- 训练损失曲线逐步下降，收敛行为正常
- 实验记录保存、列表查询、详情查询均正常
- IID 和 Non-IID 两种切分策略均可正常运行
- 性能指标（加密、聚合、解密耗时）正常输出
