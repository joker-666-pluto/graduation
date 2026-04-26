# 模块 1 第二阶段完成情况

## 1. 当前结论

模块 1 第二阶段已完成，当前后端已经具备“本地模拟多计算节点”的联合统计与联合建模能力。

这一阶段不再追求真实分布式部署，而是采用单机后端模拟多参与方的方式完成：

- 多参与方数据切分
- 本地中间量计算
- 同态加密聚合
- 明文集中结果对比
- 实验记录与性能评估

对于毕设演示、论文实验和接口联调来说，这一版本已经可以作为模块 1 的完整后端实现。

## 2. 第二阶段目标完成情况

### 2.1 多节点模拟方式

已完成，当前统一采用“单后端模拟多个计算节点”的方案：

- 每个参与方在逻辑上视为独立节点
- 各参与方持有各自数据分片
- 各参与方本地计算统计量或梯度
- 本地结果加密后再汇总
- 服务端只做密文聚合与统一解密

说明：

- 不涉及真实机器部署
- 不依赖容器编排或多进程通信
- 更适合课程答辩和实验复现

### 2.2 IID / Non-IID 数据切分

已完成，当前 `POST /module1/datasets/partition` 支持：

- `strategy = "iid"`
- `strategy = "non_iid"`

当前返回结果包括：

- `label_field`
- 每个参与方的样本数量
- 每个参与方标签最小值 `label_min`
- 每个参与方标签最大值 `label_max`

用途：

- 展示不同参与方数据分布是否均匀
- 为联合建模实验提供 IID / Non-IID 场景

### 2.3 联合线性回归

已完成，当前新增接口：

- `POST /module1/analysis/regression/linear`

实现方式：

- 各参与方本地计算 `X^T X` 与 `X^T y`
- 对局部中间量进行向量加密
- 服务端完成密文聚合
- 解密后求解全局线性回归参数

当前返回内容包括：

- 截距对比
- 各特征系数对比
- `mse`
- `rmse`
- `r2`
- 安全计算与明文集中计算误差
- 性能耗时信息

### 2.4 联合逻辑回归

已完成，当前新增接口：

- `POST /module1/analysis/regression/logistic`

实现方式：

- 使用本地模拟多参与方的联合梯度下降
- 各参与方按当前全局参数计算本地梯度
- 梯度向量加密后做密文聚合
- 聚合后更新统一模型参数

当前支持参数：

- `learning_rate`
- `epochs`
- `l2_lambda`

当前返回内容包括：

- 截距对比
- 各特征系数对比
- `accuracy`
- `precision`
- `recall`
- `f1`
- `log_loss`
- 安全计算与明文集中计算误差
- 性能耗时信息

说明：

- 当前实现为二分类逻辑回归
- 适合 `breast_cancer` 与 `adult_income`
- 适合论文中的“联合风险分类”或“联合疾病分类”场景

### 2.5 实验记录与性能评估

已完成，当前新增接口：

- `POST /module1/analysis/experiments/run`
- `GET /module1/analysis/experiments/records`
- `GET /module1/analysis/experiments/records/{experiment_id}`

当前实验记录能力包括：

- 保存实验任务类型
- 保存数据集与切分参数
- 保存参与方分区预览
- 保存任务结果快照
- 保存性能耗时指标

当前性能评估统一输出：

- `secure_total_ms`
- `plain_total_ms`
- `local_compute_total_ms`
- `encryption_total_ms`
- `aggregation_total_ms`
- `decryption_total_ms`

这样可以直接用于论文中的实验表格、性能对比图和接口截图。

## 3. 当前已开放接口

### 3.1 数据集接口

- `GET /module1/datasets`
- `GET /module1/datasets/{dataset_name}`
- `POST /module1/datasets/partition`

### 3.2 统计分析接口

- `POST /module1/analysis/stats/mean`
- `POST /module1/analysis/stats/variance`
- `POST /module1/analysis/stats/frequency`
- `POST /module1/analysis/correlation/pearson`

### 3.3 联合建模接口

- `POST /module1/analysis/regression/linear`
- `POST /module1/analysis/regression/logistic`

### 3.4 实验接口

- `POST /module1/analysis/experiments/run`
- `GET /module1/analysis/experiments/records`
- `GET /module1/analysis/experiments/records/{experiment_id}`

## 4. 当前技术路线

当前模块 1 的技术路线如下：

- 后端框架：FastAPI
- 环境管理：uv
- 同态方案：TenSEAL CKKS
- 数据集来源：scikit-learn + UCI Adult
- 计算方式：单机模拟多参与方
- 统计任务：联合均值、方差、频数、相关性
- 建模任务：联合线性回归、联合逻辑回归
- 实验能力：实验记录 + 性能评估

## 5. 当前适合的演示场景

当前最适合的演示场景包括：

- `diabetes`
  - 多医院联合指标分析
  - 联合线性回归
- `breast_cancer`
  - 多医院联合疾病分类
  - 联合逻辑回归
- `adult_income`
  - 多机构联合收入分类
  - 联合风险分析

## 6. 当前边界

当前版本已经满足第二阶段目标，但仍有以下边界：

- 不是实际分布式部署
- 未实现真实跨节点通信
- 未实现更复杂的同态推理链路
- 逻辑回归当前为二分类版本

这些内容如果后续需要，可以作为第三阶段或论文扩展工作处理。

## 7. 启动方式

在 `backend/` 目录下运行：

```bash
uv run uvicorn app.main:app --reload
```

启动后可通过 `/docs` 直接查看并测试全部接口。

## 8. 当前验证情况

当前已补充并通过后端自动化测试，覆盖内容包括：

- IID / Non-IID 切分
- 联合均值统计
- 联合线性回归
- 联合逻辑回归
- 实验记录生成与查询
