# 使用 SQLite 持久化实验记录

## 目标

将 `ExperimentService` 中的内存列表存储替换为 SQLite 持久化存储，服务重启后实验记录不丢失。

## 方案

- 使用 Python 内置 `sqlite3` 模块，**零外部依赖**
- 单表 `experiments`，扁平字段用列存储，嵌套对象（`partition_preview`、`performance`、`result`）用 JSON 文本列存储
- 仅改动 1 个文件：`backend/app/services/experiment_service.py`
- 数据库文件位置：`backend/data/experiments.db`（自动创建）

## 数据库表结构

```sql
CREATE TABLE IF NOT EXISTS experiments (
    experiment_id  TEXT PRIMARY KEY,
    created_at     TEXT NOT NULL,
    task_type      TEXT NOT NULL,
    dataset_name   TEXT NOT NULL,
    party_count    INTEGER NOT NULL,
    strategy       TEXT NOT NULL,
    partition_preview TEXT NOT NULL,   -- JSON
    performance    TEXT NOT NULL,      -- JSON
    result         TEXT NOT NULL       -- JSON
);
```

## 实现步骤

### 步骤 1：改造 `ExperimentService`

在 `backend/app/services/experiment_service.py` 中：

1. 新增 `_init_db()` 方法：连接 SQLite，建表（`CREATE TABLE IF NOT EXISTS`），确保 `data/` 目录存在
2. 将 `__init__` 中的 `self._records = []` 替换为 `self._conn = self._init_db()`
3. 改造 `run()` 方法：插入记录后执行 `INSERT INTO experiments` SQL
4. 改造 `list_records()` 方法：执行 `SELECT` 查询，反序列化为 `ExperimentRecordSummary` 列表
5. 改造 `get_record()` 方法：执行 `SELECT WHERE experiment_id = ?`，反序列化为 `ExperimentRecord`
6. 辅助方法 `_row_to_record()`：将数据库行转为 `ExperimentRecord`（对 JSON 列做 `json.loads` + Pydantic `model_validate`）

### 步骤 2：验证

启动后端服务，通过前端或 API 测试：
- 运行实验 → 检查记录是否写入 SQLite
- 重启服务 → 检查历史记录是否仍可查询
- 查询单条记录 → 检查详情是否完整

## 不做的事情

- 不引入 ORM（如 SQLAlchemy）
- 不新增 Python 依赖
- 不修改 Pydantic 模型定义
- 不修改前端代码
- 不修改 API 接口契约
