# Checklist

- [ ] California Housing 数据集可通过 `dataset_service.load_dataframe("california_housing")` 正确加载，标签字段为 `median_house_value`
- [ ] Bike Sharing 数据集可通过 `dataset_service.load_dataframe("bike_sharing")` 正确加载，标签字段为 `cnt`
- [ ] 两个新数据集出现在 `GET /module1/datasets` 列表中（复用模块一数据集接口）
- [ ] `POST /module2/federated/train` 接口在 California Housing 数据集上可正常返回训练结果
- [ ] `POST /module2/federated/train` 接口在 Bike Sharing 数据集上可正常返回训练结果
- [ ] 训练结果包含联邦模型与集中式模型的测试集指标对比（MSE、RMSE、MAE、R²）
- [ ] 训练结果包含训练损失曲线数据 `round_losses`，长度等于训练轮数
- [ ] 性能指标包含 local_compute_total_ms、encryption_total_ms、aggregation_total_ms、decryption_total_ms
- [ ] CKKS 加密梯度聚合后的模型参数与明文集中式训练结果误差在合理范围内（CKKS 精度）
- [ ] IID 和 Non-IID 两种切分策略均可正常运行
- [ ] `POST /module2/federated/experiments/run` 可保存实验记录到 SQLite
- [ ] `GET /module2/federated/experiments/records` 可返回实验记录列表
- [ ] `GET /module2/federated/experiments/records/{experiment_id}` 可返回单条实验记录详情
- [ ] 后端服务可正常启动，无导入错误
